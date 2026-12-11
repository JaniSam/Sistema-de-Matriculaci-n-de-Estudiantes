from django.db import models
from django.conf import settings

class Carrera(models.Model):
    nombre_carrera = models.CharField(max_length=150, unique=True)
    duracion = models.PositiveIntegerField(help_text="Duración en semestres o años")

    def __str__(self):
        return self.nombre_carrera

class Materia(models.Model):
    carrera = models.ForeignKey(Carrera, on_delete=models.CASCADE, related_name='materias')
    nombre_materia = models.CharField(max_length=150)
    semestre = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.nombre_materia} ({self.carrera.nombre_carrera} - Sem. {self.semestre})"

class Estudiante(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='perfil_estudiante'
    )
    telefono = models.CharField(max_length=30, blank=True)
    carrera = models.ForeignKey(Carrera, on_delete=models.PROTECT, null=True, blank=True)

    def __str__(self):
        return f"{self.usuario.cedula} - {self.usuario.first_name} {self.usuario.last_name}"

class Horario(models.Model):
    DIAS = (
        ('LUNES', 'Lunes'),
        ('MARTES', 'Martes'),
        ('MIERCOLES', 'Miércoles'),
        ('JUEVES', 'Jueves'),
        ('VIERNES', 'Viernes'),
        ('SABADO', 'Sábado'),
    )
    materia = models.ForeignKey(Materia, on_delete=models.CASCADE, related_name='horarios')
    dia_semana = models.CharField(max_length=15, choices=DIAS)
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    aula = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.materia.nombre_materia} - {self.dia_semana} ({self.hora_inicio} a {self.hora_fin})"

class Matricula(models.Model):
    ESTADOS = (
        ('ACTIVA', 'Activa'),
        ('APROBADA', 'Aprobada'),
        ('ANULADA', 'Anulada'),
    )
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE, related_name='matriculas')
    materia = models.ForeignKey(Materia, on_delete=models.CASCADE, related_name='matriculas')
    fecha_inscripcion = models.DateField(auto_now_add=True)
    estado = models.CharField(max_length=15, choices=ESTADOS, default='ACTIVA')

    class Meta:
        unique_together = ('estudiante', 'materia')

    def __str__(self):
        return f"{self.estudiante} -> {self.materia.nombre_materia}"

class Examen(models.Model):
    TIPOS = (
        ('PARCIAL_1', 'Primer Parcial'),
        ('PARCIAL_2', 'Segundo Parcial'),
        ('FINAL', 'Examen Final'),
        ('RECUPERATORIO', 'Recuperatorio'),
    )
    materia = models.ForeignKey(Materia, on_delete=models.CASCADE, related_name='examenes')
    tipo = models.CharField(max_length=20, choices=TIPOS, default='FINAL')
    fecha_examen = models.DateField()
    hora_inicio = models.TimeField()
    aula = models.CharField(max_length=50)

    class Meta:
        verbose_name = "Examen"
        verbose_name_plural = "Exámenes"

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.materia.nombre_materia} ({self.fecha_examen})"

class Calificacion(models.Model):
    matricula = models.ForeignKey(Matricula, on_delete=models.CASCADE, related_name='calificaciones')
    examen = models.ForeignKey(Examen, on_delete=models.CASCADE)
    nota = models.DecimalField(max_digits=4, decimal_places=2)
    observacion = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = "Calificación"
        verbose_name_plural = "Calificaciones"

    def __str__(self):
        return f"{self.matricula.estudiante} - {self.examen}: {self.nota}"
