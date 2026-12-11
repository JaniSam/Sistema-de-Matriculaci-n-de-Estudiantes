from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from usuarios.models import Usuario, BitacoraAuditoria
from academico.models import Matricula, Horario, Examen, Calificacion

def obtener_ip(request):
    x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    return x_forwarded.split(',')[0] if x_forwarded else request.META.get('REMOTE_ADDR')

def login_estudiante(request):
    if request.user.is_authenticated:
        return redirect('dashboard_estudiante')

    if request.method == 'POST':
        cedula = request.POST.get('cedula', '').strip()
        password = request.POST.get('password', '').strip()

        user = authenticate(request, username=cedula, password=password)
        if user is not None:
            if user.rol == 'ESTUDIANTE' and hasattr(user, 'perfil_estudiante'):
                login(request, user)
                return redirect('dashboard_estudiante')
            else:
                messages.error(request, "Esta cuenta no corresponde a un estudiante matriculado.")
        else:
            messages.error(request, "Cédula o contraseña incorrectas.")

    return render(request, 'portal_estudiante/login.html')

def recuperar_password(request):
    """Autogestión de olvido de contraseña validando Cédula + Correo registrado."""
    if request.method == 'POST':
        cedula = request.POST.get('cedula', '').strip()
        email = request.POST.get('email', '').strip().lower()
        nueva_pass = request.POST.get('nueva_password', '').strip()
        confirmar_pass = request.POST.get('confirmar_password', '').strip()

        if nueva_pass != confirmar_pass:
            messages.error(request, "Las contraseñas nuevas no coinciden.")
            return render(request, 'portal_estudiante/recuperar.html')

        if len(nueva_pass) < 6:
            messages.error(request, "La contraseña debe tener al menos 6 caracteres.")
            return render(request, 'portal_estudiante/recuperar.html')

        try:
            user = Usuario.objects.get(cedula=cedula, email__iexact=email, rol='ESTUDIANTE')
            user.set_password(nueva_pass)
            user.save()

            BitacoraAuditoria.objects.create(
                usuario=user,
                accion="RECUPERACION_CLAVE_WEB",
                detalle="El estudiante restableció su contraseña mediante autogestión web.",
                ip_origen=obtener_ip(request)
            )
            messages.success(request, "Contraseña restablecida con éxito. Ya puedes ingresar.")
            return redirect('login_estudiante')
        except Usuario.DoesNotExist:
            messages.error(request, "No se encontró un estudiante con esa combinación de Cédula y Correo.")

    return render(request, 'portal_estudiante/recuperar.html')

@login_required(login_url='login_estudiante')
def dashboard_estudiante(request):
    if request.user.rol != 'ESTUDIANTE' or not hasattr(request.user, 'perfil_estudiante'):
        logout(request)
        return redirect('login_estudiante')

    estudiante = request.user.perfil_estudiante
    matriculas = Matricula.objects.filter(estudiante=estudiante, estado='ACTIVA').select_related('materia', 'materia__carrera')
    materias_ids = [m.materia.id for m in matriculas]

    horarios = Horario.objects.filter(materia_id__in=materias_ids).select_related('materia').order_by('dia_semana', 'hora_inicio')
    examenes = Examen.objects.filter(materia_id__in=materias_ids).select_related('materia').order_by('fecha_examen', 'hora_inicio')
    calificaciones = Calificacion.objects.filter(matricula__in=matriculas).select_related('matricula__materia', 'examen')

    context = {
        'estudiante': estudiante,
        'matriculas': matriculas,
        'horarios': horarios,
        'examenes': examenes,
        'calificaciones': calificaciones,
    }
    return render(request, 'portal_estudiante/dashboard.html', context)

@login_required(login_url='login_estudiante')
def cambiar_password(request):
    """Permite al estudiante cambiar su clave estando logueado."""
    if request.method == 'POST':
        actual = request.POST.get('password_actual', '').strip()
        nueva = request.POST.get('nueva_password', '').strip()
        confirmar = request.POST.get('confirmar_password', '').strip()

        if not request.user.check_password(actual):
            messages.error(request, "La contraseña actual es incorrecta.")
        elif nueva != confirmar or len(nueva) < 6:
            messages.error(request, "La nueva contraseña debe tener al menos 6 caracteres y coincidir.")
        else:
            request.user.set_password(nueva)
            request.user.save()
            update_session_auth_hash(request, request.user)
            BitacoraAuditoria.objects.create(
                usuario=request.user,
                accion="CAMBIO_CLAVE_WEB",
                detalle="El estudiante cambió su contraseña desde su perfil.",
                ip_origen=obtener_ip(request)
            )
            messages.success(request, "Tu contraseña se actualizó correctamente.")
            return redirect('dashboard_estudiante')

    return render(request, 'portal_estudiante/cambiar_clave.html')

def logout_estudiante(request):
    logout(request)
    return redirect('login_estudiante')
