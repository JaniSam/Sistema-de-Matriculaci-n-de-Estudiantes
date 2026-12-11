# Sistema Universitario Integral - UNIGRAN (Universidad Gran Asunción)

Plataforma híbrida (Escritorio + Web) desarrollada en **Python** para la gestión administrativa de matriculaciones, calificaciones y autogestión académica estudiantil.

---

## 1. Stack Tecnológico y Herramientas Utilizadas
* **Lenguaje Principal:** Python 3.12 (100% Python; **no utiliza PHP**).
* **Framework Backend & Web:** Django 6.1 y Django REST Framework (DRF).
* **Interfaz de Escritorio:** Tkinter (`ttk` con estilos personalizados) + `requests`.
* **Frontend Web:** HTML5, CSS3 responsivo nativo (sin dependencias de CDN externos) y Django Templates.
* **Base de Datos:** SQLite 3 (`db.sqlite3`), base de datos relacional transaccional (ACID) gestionada mediante el ORM de Django (migrable a PostgreSQL/MySQL sin modificar la lógica de negocio).

---

## 2. Arquitectura del Sistema (Patrón MVT)
El proyecto implementa el patrón arquitectónico **MVT (Modelo - Vista - Template)** propio de Django, equivalente al clásico **MVC (Modelo - Vista - Controlador)**:

| Capa MVT | Equivalente MVC | Ubicación en el Proyecto | Función |
| :--- | :--- | :--- | :--- |
| **Model (Modelo)** | Modelo | `usuarios/models.py`<br>`academico/models.py` | Define las entidades relacionales (`Usuario`, `BitacoraAuditoria`, `Carrera`, `Materia`, `Estudiante`, `Matricula`, `Horario`, `Examen`, `Calificacion`). |
| **Template (Plantilla)** | Vista | `portal_estudiante/templates/`<br>`app_matriculacion.py` | Interfaz gráfica web para el alumno e interfaz de escritorio para secretaría/administración. |
| **View (Vista)** | Controlador | `academico/views.py`<br>`portal_estudiante/views.py` | Procesa las peticiones HTTP/API, valida roles, ejecuta transacciones atómicas y registra la auditoría. |

---

## 3. Estructura del Proyecto
```text
Sistema_Universidad/
├── backend_web/                  # Núcleo servidor Django, API REST y Portal Web
│   ├── config/                   # Configuración global y enrutamiento (settings.py, urls.py)
│   ├── usuarios/                 # Gestión de usuarios personalizados, roles y bitácora
│   ├── academico/                # Modelos académicos, serializadores y endpoints API
│   ├── portal_estudiante/        # Vistas web y plantillas HTML del portal estudiantil
│   ├── db.sqlite3                # Base de datos relacional SQLite
│   └── manage.py                 # Utilidad de administración de Django
├── sistema_escritorio/           # Aplicación cliente de escritorio
│   └── app_matriculacion.py      # Interfaz Tkinter conectada vía API REST
├── requirements.txt              # Dependencias del proyecto
└── README.md                     # Documentación técnica
```

---

## 4. Seguridad Implementada
* **Encriptación de Contraseñas:** Hash seguro mediante algoritmo PBKDF2-SHA256 nativo de Django (nunca se almacenan claves en texto plano).
* **Control de Acceso Basado en Roles (RBAC):** Separación estricta entre `ADMIN`, `SECRETARIA` y `ESTUDIANTE`.
* **Comunicación Desacoplada por Token:** La aplicación de escritorio no accede directamente al archivo de base de datos, sino mediante una API REST protegida con `TokenAuthentication`.
* **Auditoría y Trazabilidad:** Registro automático en `BitacoraAuditoria` de inicios de sesión, matriculaciones, carga de notas, creación de usuarios y cambios de contraseña, almacenando usuario, fecha, hora e IP de origen.
* **Protección Web:** Defensa integrada contra ataques CSRF, XSS e inyección SQL.

---

## 5. Guía de Instalación Rápida
1. Clonar o copiar el proyecto en la máquina destino (sin incluir la carpeta `venv`).
2. Crear y activar el entorno virtual:
   ```bash
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
3. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
4. Iniciar el servidor web:
   ```bash
   cd backend_web
   python manage.py runserver
   ```
5. En otra terminal, iniciar la aplicación de escritorio:
   ```bash
   cd sistema_escritorio
   python app_matriculacion.py
   ```
