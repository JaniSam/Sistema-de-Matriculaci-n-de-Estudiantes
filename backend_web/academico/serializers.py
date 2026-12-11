from rest_framework import serializers
from usuarios.models import Usuario, BitacoraAuditoria
from .models import Carrera, Materia, Estudiante, Matricula, Horario, Examen, Calificacion

class CarreraSerializer(serializers.ModelSerializer):
    class Meta:
        model = Carrera
        fields = ['id', 'nombre_carrera', 'duracion']

class MateriaSerializer(serializers.ModelSerializer):
    carrera_nombre = serializers.CharField(source='carrera.nombre_carrera', read_only=True)

    class Meta:
        model = Materia
        fields = ['id', 'nombre_materia', 'semestre', 'carrera', 'carrera_nombre']

class ExamenSerializer(serializers.ModelSerializer):
    materia_nombre = serializers.CharField(source='materia.nombre_materia', read_only=True)
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)

    class Meta:
        model = Examen
        fields = ['id', 'materia', 'materia_nombre', 'tipo', 'tipo_display', 'fecha_examen', 'hora_inicio', 'aula']

class HorarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Horario
        fields = ['id', 'materia', 'dia_semana', 'hora_inicio', 'hora_fin', 'aula']

class RegistroMatriculaSerializer(serializers.Serializer):
    cedula = serializers.CharField(max_length=20)
    nombre = serializers.CharField(max_length=150)
    apellido = serializers.CharField(max_length=150)
    email = serializers.EmailField(required=False, allow_blank=True)
    telefono = serializers.CharField(max_length=30, required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, min_length=6)
    carrera_id = serializers.IntegerField()
    materias_ids = serializers.ListField(child=serializers.IntegerField(), allow_empty=False)

class CrearUsuarioAdminSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    cedula = serializers.CharField(max_length=20)
    nombre = serializers.CharField(max_length=150)
    apellido = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    rol = serializers.ChoiceField(choices=['ADMIN', 'SECRETARIA'])
    password = serializers.CharField(write_only=True, min_length=6)

class CargarCalificacionSerializer(serializers.Serializer):
    matricula_id = serializers.IntegerField()
    examen_id = serializers.IntegerField()
    nota = serializers.DecimalField(max_digits=4, decimal_places=2, min_value=1, max_value=5)
    observacion = serializers.CharField(max_length=200, required=False, allow_blank=True)
