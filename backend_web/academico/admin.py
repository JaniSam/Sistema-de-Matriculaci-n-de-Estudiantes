from django.contrib import admin
from .models import Carrera, Materia, Horario, Estudiante, Matricula, Examen, Calificacion

admin.site.register(Carrera)
admin.site.register(Materia)
admin.site.register(Horario)
admin.site.register(Estudiante)
admin.site.register(Matricula)
admin.site.register(Examen)
admin.site.register(Calificacion)
