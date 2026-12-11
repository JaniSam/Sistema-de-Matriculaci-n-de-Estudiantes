from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, BitacoraAuditoria

@admin.register(Usuario)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'cedula', 'email', 'rol', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Información Universitaria', {'fields': ('rol', 'cedula')}),
    )

@admin.register(BitacoraAuditoria)
class BitacoraAdmin(admin.ModelAdmin):
    list_display = ('fecha_hora', 'usuario', 'accion', 'ip_origen')
    readonly_fields = ('fecha_hora', 'usuario', 'accion', 'detalle', 'ip_origen')
