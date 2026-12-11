from django.contrib import admin
from django.urls import path
from academico.views import (
    LoginEscritorioAPIView, CatalogoAcademicoView, MatricularEstudianteAPIView,
    GestionAcademicaAPIView, ConsultaRegistrosBDView, CrearUsuarioSistemaAPIView
)
from portal_estudiante.views import (
    login_estudiante, dashboard_estudiante, logout_estudiante,
    recuperar_password, cambiar_password
)

urlpatterns = [
    path('admin/', admin.site.urls),
    # Portal Web del Estudiante + Autogestión
    path('', login_estudiante, name='login_estudiante'),
    path('recuperar-clave/', recuperar_password, name='recuperar_password'),
    path('mi-portal/', dashboard_estudiante, name='dashboard_estudiante'),
    path('cambiar-clave/', cambiar_password, name='cambiar_password'),
    path('salir/', logout_estudiante, name='logout_estudiante'),
    # API Segura para Sistema de Escritorio
    path('api/login/', LoginEscritorioAPIView.as_view(), name='api_login'),
    path('api/catalogo/', CatalogoAcademicoView.as_view(), name='api_catalogo'),
    path('api/matricular/', MatricularEstudianteAPIView.as_view(), name='api_matricular'),
    path('api/gestion-academica/', GestionAcademicaAPIView.as_view(), name='api_gestion_academica'),
    path('api/registros-bd/', ConsultaRegistrosBDView.as_view(), name='api_registros_bd'),
    path('api/crear-usuario/', CrearUsuarioSistemaAPIView.as_view(), name='api_crear_usuario'),
]
