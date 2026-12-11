from django.db import models
from django.contrib.auth.models import AbstractUser

class Usuario(AbstractUser):
    ROLES = (
        ('ADMIN', 'Administrador'),
        ('SECRETARIA', 'Secretaría / Matriculación'),
        ('ESTUDIANTE', 'Estudiante'),
    )
    cedula = models.CharField(max_length=20, unique=True, verbose_name="Cédula de Identidad")
    rol = models.CharField(max_length=15, choices=ROLES, default='ESTUDIANTE')

    def __str__(self):
        return f"{self.username} - {self.get_full_name()} ({self.rol})"


class BitacoraAuditoria(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True)
    accion = models.CharField(max_length=100)
    detalle = models.TextField()
    ip_origen = models.GenericIPAddressField(null=True, blank=True)
    fecha_hora = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha_hora']
        verbose_name = "Registro de Auditoría"
        verbose_name_plural = "Bitácora de Auditoría"

    def __str__(self):
        return f"[{self.fecha_hora}] {self.usuario} - {self.accion}"
