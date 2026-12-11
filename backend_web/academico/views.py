from django.db import transaction
from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny
from usuarios.models import Usuario, BitacoraAuditoria
from .models import Carrera, Materia, Estudiante, Matricula, Horario, Examen, Calificacion
from .serializers import (
    CarreraSerializer, MateriaSerializer, ExamenSerializer, HorarioSerializer,
    RegistroMatriculaSerializer, CrearUsuarioAdminSerializer, CargarCalificacionSerializer
)

def obtener_ip(request):
    x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    return x_forwarded.split(',')[0] if x_forwarded else request.META.get('REMOTE_ADDR')

def es_personal_autorizado(user):
    return user.is_authenticated and (user.rol in ['ADMIN', 'SECRETARIA'] or user.is_superuser)

class LoginEscritorioAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username', '').strip()
        password = request.data.get('password', '').strip()

        user = authenticate(request, username=username, password=password)
        if not user:
            return Response({'error': 'Usuario o contraseña incorrectos.'}, status=status.HTTP_400_BAD_REQUEST)

        if not es_personal_autorizado(user):
            return Response({'error': 'Rol sin permisos para el sistema de escritorio.'}, status=status.HTTP_403_FORBIDDEN)

        token, _ = Token.objects.get_or_create(user=user)
        BitacoraAuditoria.objects.create(
            usuario=user, accion="LOGIN_ESCRITORIO",
            detalle=f"Acceso exitoso ({user.rol}).", ip_origen=obtener_ip(request)
        )
        return Response({'token': token.key, 'usuario': user.username, 'rol': user.rol})

class CatalogoAcademicoView(APIView):
    def get(self, request):
        if not es_personal_autorizado(request.user):
            return Response({'error': 'Acceso denegado.'}, status=status.HTTP_403_FORBIDDEN)

        carreras = CarreraSerializer(Carrera.objects.all(), many=True).data
        materias = MateriaSerializer(Materia.objects.select_related('carrera').all(), many=True).data
        examenes = ExamenSerializer(Examen.objects.select_related('materia').all(), many=True).data
        return Response({'carreras': carreras, 'materias': materias, 'examenes': examenes})

class MatricularEstudianteAPIView(APIView):
    def post(self, request):
        if not es_personal_autorizado(request.user):
            return Response({'error': 'Acceso denegado.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = RegistroMatriculaSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        datos = serializer.validated_data
        try:
            with transaction.atomic():
                carrera = Carrera.objects.get(id=datos['carrera_id'])
                usuario, creado = Usuario.objects.get_or_create(
                    cedula=datos['cedula'],
                    defaults={
                        'username': datos['cedula'],
                        'first_name': datos['nombre'],
                        'last_name': datos['apellido'],
                        'email': datos.get('email', ''),
                        'rol': 'ESTUDIANTE',
                    }
                )
                if creado:
                    usuario.set_password(datos['password'])
                    usuario.save()

                estudiante, _ = Estudiante.objects.update_or_create(
                    usuario=usuario,
                    defaults={'telefono': datos.get('telefono', ''), 'carrera': carrera}
                )

                materias_matriculadas = []
                for mat_id in datos['materias_ids']:
                    materia = Materia.objects.get(id=mat_id, carrera=carrera)
                    _, mat_creada = Matricula.objects.get_or_create(
                        estudiante=estudiante, materia=materia, defaults={'estado': 'ACTIVA'}
                    )
                    if mat_creada:
                        materias_matriculadas.append(materia.nombre_materia)

                BitacoraAuditoria.objects.create(
                    usuario=request.user, accion="MATRICULACION",
                    detalle=f"Matriculó a {usuario.cedula} en: {', '.join(materias_matriculadas) or 'Sin cambios'}",
                    ip_origen=obtener_ip(request)
                )
                return Response({
                    'mensaje': 'Matriculación procesada correctamente.',
                    'estudiante': f"{usuario.first_name} {usuario.last_name}",
                    'usuario_web': usuario.username,
                    'materias_nuevas': materias_matriculadas
                }, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

class GestionAcademicaAPIView(APIView):
    """Permite crear horarios, exámenes y cargar calificaciones desde el escritorio."""
    def post(self, request):
        if not es_personal_autorizado(request.user):
            return Response({'error': 'Acceso denegado.'}, status=status.HTTP_403_FORBIDDEN)

        tipo_accion = request.data.get('accion')

        if tipo_accion == 'CREAR_HORARIO':
            ser = HorarioSerializer(data=request.data)
            if ser.is_valid():
                h = ser.save()
                BitacoraAuditoria.objects.create(
                    usuario=request.user, accion="CREAR_HORARIO",
                    detalle=f"Horario creado: {h}", ip_origen=obtener_ip(request)
                )
                return Response({'mensaje': 'Horario registrado correctamente.'}, status=status.HTTP_201_CREATED)
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)

        elif tipo_accion == 'CREAR_EXAMEN':
            ser = ExamenSerializer(data=request.data)
            if ser.is_valid():
                ex = ser.save()
                BitacoraAuditoria.objects.create(
                    usuario=request.user, accion="CREAR_EXAMEN",
                    detalle=f"Examen programado: {ex}", ip_origen=obtener_ip(request)
                )
                return Response({'mensaje': 'Examen registrado correctamente.'}, status=status.HTTP_201_CREATED)
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)

        elif tipo_accion == 'CARGAR_NOTA':
            ser = CargarCalificacionSerializer(data=request.data)
            if ser.is_valid():
                d = ser.validated_data
                mat = Matricula.objects.get(id=d['matricula_id'])
                ex = Examen.objects.get(id=d['examen_id'])
                cal, _ = Calificacion.objects.update_or_create(
                    matricula=mat, examen=ex,
                    defaults={'nota': d['nota'], 'observacion': d.get('observacion', '')}
                )
                BitacoraAuditoria.objects.create(
                    usuario=request.user, accion="CARGAR_NOTA",
                    detalle=f"Nota {cal.nota} cargada a {mat.estudiante.usuario.cedula} en {ex}",
                    ip_origen=obtener_ip(request)
                )
                return Response({'mensaje': 'Calificación guardada con éxito.'}, status=status.HTTP_201_CREATED)
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)

        return Response({'error': 'Acción no válida.'}, status=status.HTTP_400_BAD_REQUEST)

class ConsultaRegistrosBDView(APIView):
    """Devuelve registros reales de la BD para el visor del sistema de escritorio."""
    def get(self, request):
        if not es_personal_autorizado(request.user):
            return Response({'error': 'Acceso denegado.'}, status=status.HTTP_403_FORBIDDEN)

        matriculas = []
        for m in Matricula.objects.select_related('estudiante__usuario', 'materia', 'materia__carrera').all():
            notas = [f"{c.examen.get_tipo_display()}: {c.nota}" for c in m.calificaciones.all()]
            matriculas.append({
                'matricula_id': m.id,
                'cedula': m.estudiante.usuario.cedula,
                'estudiante': f"{m.estudiante.usuario.first_name} {m.estudiante.usuario.last_name}",
                'carrera': m.materia.carrera.nombre_carrera,
                'materia_id': m.materia.id,
                'materia': m.materia.nombre_materia,
                'estado': m.estado,
                'notas': ", ".join(notas) if notas else "Sin notas"
            })

        auditoria = [
            {
                'fecha': a.fecha_hora.strftime("%d/%m/%Y %H:%M"),
                'usuario': a.usuario.username if a.usuario else "Sistema",
                'accion': a.accion,
                'detalle': a.detalle,
                'ip': a.ip_origen or "-"
            }
            for a in BitacoraAuditoria.objects.all()[:30]
        ]

        return Response({'matriculas': matriculas, 'auditoria': auditoria})

class CrearUsuarioSistemaAPIView(APIView):
    """Permite a un Administrador crear nuevos usuarios de Secretaría o Admin."""
    def post(self, request):
        if not (request.user.rol == 'ADMIN' or request.user.is_superuser):
            return Response({'error': 'Solo un Administrador puede crear usuarios internos.'}, status=status.HTTP_403_FORBIDDEN)

        ser = CrearUsuarioAdminSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)

        d = ser.validated_data
        if Usuario.objects.filter(username=d['username']).exists() or Usuario.objects.filter(cedula=d['cedula']).exists():
            return Response({'error': 'Ya existe un usuario con ese username o cédula.'}, status=status.HTTP_400_BAD_REQUEST)
        nuevo = Usuario.objects.create_user(
            username=d['username'],
            cedula=d['cedula'],
            first_name=d['nombre'],
            last_name=d['apellido'],
            email=d['email'],
            rol=d['rol'],
            password=d['password'],
            is_staff=True
        )
        BitacoraAuditoria.objects.create(
            usuario=request.user, accion="CREAR_USUARIO_INTERNO",
            detalle=f"Creó usuario {nuevo.username} con rol {nuevo.rol}", ip_origen=obtener_ip(request)
        )
        return Response({'mensaje': f"Usuario '{nuevo.username}' ({nuevo.rol}) creado correctamente."}, status=status.HTTP_201_CREATED)

     