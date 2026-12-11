import tkinter as tk
from tkinter import ttk, messagebox
import requests

API_BASE = "http://localhost:8000/api"

# Paleta de colores moderna
COLOR_PRIMARIO = "#1e3a8a"     # Azul marino institucional
COLOR_SECUNDARIO = "#2563eb"   # Azul vibrante botones
COLOR_EXITO = "#059669"        # Verde esmeralda confirmar
COLOR_PELIGRO = "#dc2626"      # Rojo cerrar sesión
COLOR_FONDO = "#f1f5f9"        # Gris azulado muy suave
COLOR_TARJETA = "#ffffff"      # Blanco puro
COLOR_TEXTO = "#1e293b"        # Gris oscuro legible

class SistemaUniversitarioApp:
    def __init__(self, root):
        self.root = root
        self.root.title("UNIGRAN - Universidad Gran Asunción | Gestión Académica")
        self.root.geometry("920x680")
        self.root.resizable(False, False)
        self.root.configure(bg=COLOR_FONDO)

        self.configurar_estilos()

        self.http = requests.Session()
        self.http.trust_env = False

        self.token = None
        self.usuario_actual = ""
        self.rol_actual = ""
        self.carreras = []
        self.materias = []
        self.examenes = []
        self.matriculas_bd = []
        self.auditoria_bd = []
        self.materias_filtradas = []

        self.mostrar_login()

    def configurar_estilos(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TFrame", background=COLOR_FONDO)
        style.configure("Card.TFrame", background=COLOR_TARJETA, relief="flat")
        style.configure("TLabel", background=COLOR_FONDO, foreground=COLOR_TEXTO, font=("Segoe UI", 10))
        style.configure("Card.TLabel", background=COLOR_TARJETA, foreground=COLOR_TEXTO, font=("Segoe UI", 10))
        style.configure("Title.TLabel", background=COLOR_TARJETA, foreground=COLOR_PRIMARIO, font=("Segoe UI", 16, "bold"))
        style.configure("Sub.TLabel", background=COLOR_TARJETA, foreground="#64748b", font=("Segoe UI", 10))

        # LabelFrames como tarjetas blancas
        style.configure("TLabelframe", background=COLOR_TARJETA, borderwidth=1, relief="solid")
        style.configure("TLabelframe.Label", background=COLOR_TARJETA, foreground=COLOR_PRIMARIO, font=("Segoe UI", 10, "bold"))

        # Entradas y Combobox
        style.configure("TEntry", padding=6, font=("Segoe UI", 10))
        style.configure("TCombobox", padding=5, font=("Segoe UI", 10))

        # Botones con color
        style.configure("Primary.TButton", background=COLOR_SECUNDARIO, foreground="white", font=("Segoe UI", 10, "bold"), padding=8, borderwidth=0)
        style.map("Primary.TButton", background=[("active", COLOR_PRIMARIO)])

        style.configure("Success.TButton", background=COLOR_EXITO, foreground="white", font=("Segoe UI", 10, "bold"), padding=8, borderwidth=0)
        style.map("Success.TButton", background=[("active", "#047857")])

        style.configure("Danger.TButton", background=COLOR_PELIGRO, foreground="white", font=("Segoe UI", 9, "bold"), padding=6, borderwidth=0)
        style.map("Danger.TButton", background=[("active", "#b91c1c")])

        style.configure("Top.TButton", background="#3b82f6", foreground="white", font=("Segoe UI", 9, "bold"), padding=6, borderwidth=0)
        style.map("Top.TButton", background=[("active", "#1d4ed8")])

        # Pestañas modernas
        style.configure("TNotebook", background=COLOR_FONDO, borderwidth=0)
        style.configure("TNotebook.Tab", background="#cbd5e1", foreground=COLOR_TEXTO, font=("Segoe UI", 10, "bold"), padding=(14, 8))
        style.map("TNotebook.Tab", background=[("selected", COLOR_PRIMARIO)], foreground=[("selected", "white")])

        # Tablas Treeview
        style.configure("Treeview", background="white", foreground=COLOR_TEXTO, rowheight=26, fieldbackground="white", font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background=COLOR_PRIMARIO, foreground="white", font=("Segoe UI", 9, "bold"), padding=6)
        style.map("Treeview", background=[("selected", "#dbeafe")], foreground=[("selected", COLOR_PRIMARIO)])

    def limpiar_ventana(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def headers(self):
        return {"Authorization": f"Token {self.token}"}

    # ==================== 1. PANTALLA DE LOGIN ====================
    def mostrar_login(self):
        self.limpiar_ventana()

        # Franja superior decorativa
        header = tk.Frame(self.root, bg=COLOR_PRIMARIO, height=140)
        header.pack(fill="x")
        tk.Label(header, text="UNIVERSIDAD GRAN ASUNCIÓN (UNIGRAN)", bg=COLOR_PRIMARIO, fg="white", font=("Segoe UI", 15, "bold")).pack(pady=(35, 5))
        tk.Label(header, text="Plataforma de Matriculación y Gestión Estudiantil", bg=COLOR_PRIMARIO, fg="#bfdbfe", font=("Segoe UI", 10)).pack()

        # Tarjeta central blanca
        card = ttk.Frame(self.root, style="Card.TFrame", padding=35)
        card.place(relx=0.5, rely=0.56, anchor="center", width=420)

        ttk.Label(card, text="Iniciar Sesión", style="Title.TLabel").pack(anchor="w")
        ttk.Label(card, text="Ingresa tus credenciales administrativas", style="Sub.TLabel").pack(anchor="w", pady=(0, 20))

        ttk.Label(card, text="Usuario:", style="Card.TLabel").pack(anchor="w", pady=(0, 4))
        self.entry_user = ttk.Entry(card, width=40)
        self.entry_user.pack(fill="x", pady=(0, 14))
        self.entry_user.focus()

        ttk.Label(card, text="Contraseña:", style="Card.TLabel").pack(anchor="w", pady=(0, 4))
        self.entry_pass = ttk.Entry(card, width=40, show="•")
        self.entry_pass.pack(fill="x", pady=(0, 22))
        self.entry_pass.bind("<Return>", lambda e: self.iniciar_sesion())

        ttk.Button(card, text="Ingresar al Sistema", style="Primary.TButton", command=self.iniciar_sesion).pack(fill="x")

    def iniciar_sesion(self):
        username = self.entry_user.get().strip()
        password = self.entry_pass.get().strip()

        if not username or not password:
            messagebox.showwarning("Atención", "Ingrese usuario y contraseña.")
            return

        try:
            resp = self.http.post(f"{API_BASE}/login/", json={"username": username, "password": password}, timeout=5)
            data = resp.json()
            if resp.status_code == 200:
                self.token = data.get("token")
                self.usuario_actual = data.get("usuario", username)
                self.rol_actual = data.get("rol", "")
                if self.refrescar_datos():
                    self.mostrar_panel_principal()
            else:
                messagebox.showerror("Error de acceso", data.get("error", "Credenciales incorrectas."))
        except Exception as e:
            messagebox.showerror("Error de conexión", f"No se pudo conectar con Django:\n{e}")

    def refrescar_datos(self):
        try:
            r_cat = self.http.get(f"{API_BASE}/catalogo/", headers=self.headers(), timeout=5)
            r_bd = self.http.get(f"{API_BASE}/registros-bd/", headers=self.headers(), timeout=5)
            if r_cat.status_code == 200 and r_bd.status_code == 200:
                cat = r_cat.json()
                bd = r_bd.json()
                self.carreras = cat.get("carreras", [])
                self.materias = cat.get("materias", [])
                self.examenes = cat.get("examenes", [])
                self.matriculas_bd = bd.get("matriculas", [])
                self.auditoria_bd = bd.get("auditoria", [])
                return True
            messagebox.showerror("Error", "No se pudieron cargar los datos del servidor.")
            return False
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return False

    # ==================== 2. PANEL CON PESTAÑAS ====================
    def mostrar_panel_principal(self):
        self.limpiar_ventana()

        # Barra superior azul marino
        top = tk.Frame(self.root, bg=COLOR_PRIMARIO, padx=20, pady=12)
        top.pack(fill="x")

        tk.Label(
            top,
            text=f"🎓 UNIGRAN | Panel de Gestión Universitaria",
            bg=COLOR_PRIMARIO, fg="white", font=("Segoe UI", 13, "bold")
        ).pack(side="left")

        tk.Label(
            top,
            text=f"  |  Usuario: {self.usuario_actual} ({self.rol_actual})",
            bg=COLOR_PRIMARIO, fg="#93c5fd", font=("Segoe UI", 10, "bold")
        ).pack(side="left")

        ttk.Button(top, text="Cerrar Sesión", style="Danger.TButton", command=self.mostrar_login).pack(side="right")
        ttk.Button(top, text="↻ Actualizar Datos", style="Top.TButton", command=self.recargar_todo).pack(side="right", padx=10)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=18, pady=15)

        self.tab_matricula = ttk.Frame(self.notebook, padding=15)
        self.tab_academico = ttk.Frame(self.notebook, padding=15)
        self.tab_visor = ttk.Frame(self.notebook, padding=15)
        self.tab_usuarios = ttk.Frame(self.notebook, padding=15)

        self.notebook.add(self.tab_matricula, text="  1. Matricular Estudiante  ")
        self.notebook.add(self.tab_academico, text="  2. Notas, Horarios y Exámenes  ")
        self.notebook.add(self.tab_visor, text="  3. Visor de Base de Datos  ")
        self.notebook.add(self.tab_usuarios, text="  4. Crear Usuarios  ")

        self.construir_tab_matricula()
        self.construir_tab_academico()
        self.construir_tab_visor()
        self.construir_tab_usuarios()

    def recargar_todo(self):
        if self.refrescar_datos():
            self.mostrar_panel_principal()
            messagebox.showinfo("Actualizado", "Datos sincronizados con la base de datos.")

    # -------------------- PESTAÑA 1: MATRICULACIÓN --------------------
    def construir_tab_matricula(self):
        datos_frame = ttk.LabelFrame(self.tab_matricula, text="  Datos del Estudiante y Acceso Web  ", padding=15)
        datos_frame.pack(fill="x", pady=(0, 14))
        
        campos = [
            ("Cédula (Usuario Web):", "cedula", False),
            ("Nombres:", "nombre", False),
            ("Apellidos:", "apellido", False),
            ("Correo (recuperar clave):", "email", False),
            ("Teléfono:", "telefono", False),
            ("Contraseña Web (mín. 6):", "password", True),
        ]

        self.inputs_mat = {}
        for idx, (lbl, key, is_pass) in enumerate(campos):
            r, c = idx // 2, (idx % 2) * 2
            ttk.Label(datos_frame, text=lbl, style="Card.TLabel").grid(row=r, column=c, sticky="w", padx=6, pady=6)
            ent = ttk.Entry(datos_frame, width=30, show="•" if is_pass else "")
            ent.grid(row=r, column=c + 1, sticky="w", padx=(0, 18), pady=6)
            self.inputs_mat[key] = ent

        acad_frame = ttk.LabelFrame(self.tab_matricula, text="  Carrera y Materias a Cursar  ", padding=15)
        acad_frame.pack(fill="both", expand=True, pady=(0, 14))

        ttk.Label(acad_frame, text="Seleccione la Carrera:", style="Card.TLabel").pack(anchor="w")
        self.combo_carrera = ttk.Combobox(
            acad_frame,
            values=[f"{c['id']} - {c['nombre_carrera']}" for c in self.carreras],
            state="readonly", width=55
        )
        self.combo_carrera.pack(anchor="w", pady=(4, 10))
        self.combo_carrera.bind("<<ComboboxSelected>>", self.filtrar_materias)

        ttk.Label(acad_frame, text="Materias disponibles (Ctrl + Clic para elegir varias):", style="Card.TLabel").pack(anchor="w")
        self.listbox_materias = tk.Listbox(
            acad_frame, selectmode="multiple", height=7, exportselection=False,
            font=("Segoe UI", 10), bg="#f8fafc", fg=COLOR_TEXTO,
            selectbackground=COLOR_SECUNDARIO, selectforeground="white", relief="solid", borderwidth=1
        )
        self.listbox_materias.pack(fill="both", expand=True, pady=(4, 0))

        ttk.Button(
            self.tab_matricula, text="✔ Registrar Estudiante y Confirmar Matrícula",
            style="Success.TButton", command=self.enviar_matricula
        ).pack(fill="x")

    def filtrar_materias(self, event=None):
        sel = self.combo_carrera.get()
        if not sel:
            return
        cid = int(sel.split(" - ")[0])
        self.materias_filtradas = [m for m in self.materias if m["carrera"] == cid]
        self.listbox_materias.delete(0, tk.END)
        for m in self.materias_filtradas:
            self.listbox_materias.insert(tk.END, f"[Sem. {m['semestre']}] {m['nombre_materia']}")

    def enviar_matricula(self):
        if not self.combo_carrera.get() or not self.listbox_materias.curselection():
            messagebox.showwarning("Atención", "Seleccione carrera y al menos una materia.")
            return

        payload = {
            "cedula": self.inputs_mat["cedula"].get().strip(),
            "nombre": self.inputs_mat["nombre"].get().strip(),
            "apellido": self.inputs_mat["apellido"].get().strip(),
            "email": self.inputs_mat["email"].get().strip(),
            "telefono": self.inputs_mat["telefono"].get().strip(),
            "password": self.inputs_mat["password"].get().strip(),
            "carrera_id": int(self.combo_carrera.get().split(" - ")[0]),
            "materias_ids": [self.materias_filtradas[i]["id"] for i in self.listbox_materias.curselection()],
        }

        resp = self.http.post(f"{API_BASE}/matricular/", json=payload, headers=self.headers(), timeout=5)
        data = resp.json()
        if resp.status_code == 201:
            messagebox.showinfo("Éxito", f"Estudiante {data['estudiante']} matriculado correctamente.")
            self.recargar_todo()
        else:
            messagebox.showerror("Error", str(data))

    # -------------------- PESTAÑA 2: NOTAS, HORARIOS Y EXÁMENES --------------------
    def construir_tab_academico(self):
        nota_frame = ttk.LabelFrame(self.tab_academico, text="  A. Cargar Calificación a Estudiante  ", padding=12)
        nota_frame.pack(fill="x", pady=(0, 12))

        ttk.Label(nota_frame, text="Matrícula:", style="Card.TLabel").grid(row=0, column=0, sticky="w", pady=4)
        self.combo_mat_nota = ttk.Combobox(
            nota_frame,
            values=[f"{m['matricula_id']} - {m['estudiante']} ({m['materia']})" for m in self.matriculas_bd],
            state="readonly", width=46
        )
        self.combo_mat_nota.grid(row=0, column=1, padx=6, pady=4)

        ttk.Label(nota_frame, text="Examen:", style="Card.TLabel").grid(row=1, column=0, sticky="w", pady=4)
        self.combo_ex_nota = ttk.Combobox(
            nota_frame,
            values=[f"{e['id']} - {e['materia_nombre']} ({e['tipo_display']} - {e['fecha_examen']})" for e in self.examenes],
            state="readonly", width=46
        )
        self.combo_ex_nota.grid(row=1, column=1, padx=6, pady=4)

        ttk.Label(nota_frame, text="Nota (1-5):", style="Card.TLabel").grid(row=0, column=2, sticky="w", padx=(10, 0))
        self.entry_nota = ttk.Entry(nota_frame, width=14)
        self.entry_nota.grid(row=0, column=3, padx=6)

        ttk.Button(nota_frame, text="Guardar Nota", style="Success.TButton", command=self.guardar_nota).grid(
            row=1, column=2, columnspan=2, sticky="ew", padx=(10, 6)
        )

        # Sección B
        ex_frame = ttk.LabelFrame(self.tab_academico, text="  B. Programar Fecha de Examen  ", padding=12)
        ex_frame.pack(fill="x", pady=(0, 12))

        ttk.Label(ex_frame, text="Materia:", style="Card.TLabel").grid(row=0, column=0, sticky="w", pady=4)
        self.combo_mat_ex = ttk.Combobox(
            ex_frame, values=[f"{m['id']} - {m['nombre_materia']}" for m in self.materias], state="readonly", width=32
        )
        self.combo_mat_ex.grid(row=0, column=1, padx=6)

        ttk.Label(ex_frame, text="Tipo:", style="Card.TLabel").grid(row=0, column=2, sticky="w")
        self.combo_tipo_ex = ttk.Combobox(
            ex_frame, values=["PARCIAL_1", "PARCIAL_2", "FINAL", "RECUPERATORIO"], state="readonly", width=16
        )
        self.combo_tipo_ex.grid(row=0, column=3, padx=6)

        ttk.Label(ex_frame, text="Fecha:", style="Card.TLabel").grid(row=1, column=0, sticky="w", pady=4)
        self.entry_fecha_ex = ttk.Entry(ex_frame, width=16)
        self.entry_fecha_ex.insert(0, "2026-12-20")
        self.entry_fecha_ex.grid(row=1, column=1, sticky="w", padx=6)

        ttk.Label(ex_frame, text="Hora / Aula:", style="Card.TLabel").grid(row=1, column=2, sticky="w")
        sub_ex = ttk.Frame(ex_frame, style="Card.TFrame")
        sub_ex.grid(row=1, column=3, sticky="w", padx=6)
        self.entry_hora_ex = ttk.Entry(sub_ex, width=8)
        self.entry_hora_ex.insert(0, "18:30")
        self.entry_hora_ex.pack(side="left")
        self.entry_aula_ex = ttk.Entry(sub_ex, width=10)
        self.entry_aula_ex.insert(0, "Aula 1")
        self.entry_aula_ex.pack(side="left", padx=(4, 0))

        ttk.Button(ex_frame, text="Crear Examen", style="Primary.TButton", command=self.crear_examen).grid(
            row=0, column=4, rowspan=2, padx=10
        )

        # Sección C
        hor_frame = ttk.LabelFrame(self.tab_academico, text="  C. Asignar Horario de Cursada  ", padding=12)
        hor_frame.pack(fill="x")

        ttk.Label(hor_frame, text="Materia:", style="Card.TLabel").grid(row=0, column=0, sticky="w", pady=4)
        self.combo_mat_hor = ttk.Combobox(
            hor_frame, values=[f"{m['id']} - {m['nombre_materia']}" for m in self.materias], state="readonly", width=32
        )
        self.combo_mat_hor.grid(row=0, column=1, padx=6)

        ttk.Label(hor_frame, text="Día:", style="Card.TLabel").grid(row=0, column=2, sticky="w")
        self.combo_dia_hor = ttk.Combobox(
            hor_frame, values=["LUNES", "MARTES", "MIERCOLES", "JUEVES", "VIERNES", "SABADO"], state="readonly", width=15
        )
        self.combo_dia_hor.grid(row=0, column=3, padx=6)

        ttk.Label(hor_frame, text="Inicio / Fin:", style="Card.TLabel").grid(row=1, column=0, sticky="w", pady=4)
        sub_h = ttk.Frame(hor_frame, style="Card.TFrame")
        sub_h.grid(row=1, column=1, sticky="w", padx=6)
        self.entry_ini_hor = ttk.Entry(sub_h, width=8)
        self.entry_ini_hor.insert(0, "18:00")
        self.entry_ini_hor.pack(side="left")
        self.entry_fin_hor = ttk.Entry(sub_h, width=8)
        self.entry_fin_hor.insert(0, "21:00")
        self.entry_fin_hor.pack(side="left", padx=(4, 0))

        ttk.Label(hor_frame, text="Aula:", style="Card.TLabel").grid(row=1, column=2, sticky="w")
        self.entry_aula_hor = ttk.Entry(hor_frame, width=17)
        self.entry_aula_hor.insert(0, "Lab. 2")
        self.entry_aula_hor.grid(row=1, column=3, padx=6)

        ttk.Button(hor_frame, text="Guardar Horario", style="Primary.TButton", command=self.crear_horario).grid(
            row=0, column=4, rowspan=2, padx=10
        )

    def guardar_nota(self):
        if not self.combo_mat_nota.get() or not self.combo_ex_nota.get() or not self.entry_nota.get():
            messagebox.showwarning("Atención", "Complete matrícula, examen y nota.")
            return
        payload = {
            "accion": "CARGAR_NOTA",
            "matricula_id": int(self.combo_mat_nota.get().split(" - ")[0]),
            "examen_id": int(self.combo_ex_nota.get().split(" - ")[0]),
            "nota": self.entry_nota.get().strip()
        }
        resp = self.http.post(f"{API_BASE}/gestion-academica/", json=payload, headers=self.headers(), timeout=5)
        if resp.status_code == 201:
            messagebox.showinfo("Éxito", "Calificación registrada.")
            self.recargar_todo()
        else:
            messagebox.showerror("Error", str(resp.json()))

    def crear_examen(self):
        if not self.combo_mat_ex.get() or not self.combo_tipo_ex.get():
            messagebox.showwarning("Atención", "Seleccione materia y tipo de examen.")
            return
        payload = {
            "accion": "CREAR_EXAMEN",
            "materia": int(self.combo_mat_ex.get().split(" - ")[0]),
            "tipo": self.combo_tipo_ex.get(),
            "fecha_examen": self.entry_fecha_ex.get().strip(),
            "hora_inicio": self.entry_hora_ex.get().strip(),
            "aula": self.entry_aula_ex.get().strip(),
        }
        resp = self.http.post(f"{API_BASE}/gestion-academica/", json=payload, headers=self.headers(), timeout=5)
        if resp.status_code == 201:
            messagebox.showinfo("Éxito", "Examen programado.")
            self.recargar_todo()
        else:
            messagebox.showerror("Error", str(resp.json()))

    def crear_horario(self):
        if not self.combo_mat_hor.get() or not self.combo_dia_hor.get():
            messagebox.showwarning("Atención", "Seleccione materia y día.")
            return
        payload = {
            "accion": "CREAR_HORARIO",
            "materia": int(self.combo_mat_hor.get().split(" - ")[0]),
            "dia_semana": self.combo_dia_hor.get(),
            "hora_inicio": self.entry_ini_hor.get().strip(),
            "hora_fin": self.entry_fin_hor.get().strip(),
            "aula": self.entry_aula_hor.get().strip(),
        }
        resp = self.http.post(f"{API_BASE}/gestion-academica/", json=payload, headers=self.headers(), timeout=5)
        if resp.status_code == 201:
            messagebox.showinfo("Éxito", "Horario guardado.")
            self.recargar_todo()
        else:
            messagebox.showerror("Error", str(resp.json()))

    # -------------------- PESTAÑA 3: VISOR DE REGISTROS BD --------------------
    def construir_tab_visor(self):
        ttk.Label(self.tab_visor, text="📋 Estudiantes Matriculados y Calificaciones (Tiempo Real)", font=("Segoe UI", 10, "bold"), foreground=COLOR_PRIMARIO).pack(anchor="w")

        cols_mat = ("cedula", "estudiante", "carrera", "materia", "estado", "notas")
        tree_mat = ttk.Treeview(self.tab_visor, columns=cols_mat, show="headings", height=8)
        for col, txt, w in [
            ("cedula", "Cédula", 95), ("estudiante", "Estudiante", 175),
            ("carrera", "Carrera", 165), ("materia", "Materia", 155),
            ("estado", "Estado", 80), ("notas", "Calificaciones", 180)
        ]:
            tree_mat.heading(col, text=txt)
            tree_mat.column(col, width=w)
        tree_mat.pack(fill="x", pady=(6, 15))

        for m in self.matriculas_bd:
            tree_mat.insert("", tk.END, values=(m["cedula"], m["estudiante"], m["carrera"], m["materia"], m["estado"], m["notas"]))

        ttk.Label(self.tab_visor, text="🔒 Bitácora de Auditoría y Seguridad", font=("Segoe UI", 10, "bold"), foreground=COLOR_PRIMARIO).pack(anchor="w")
        cols_aud = ("fecha", "usuario", "accion", "detalle", "ip")
        tree_aud = ttk.Treeview(self.tab_visor, columns=cols_aud, show="headings", height=7)
        for col, txt, w in [
            ("fecha", "Fecha/Hora", 125), ("usuario", "Usuario", 100),
            ("accion", "Acción", 150), ("detalle", "Detalle", 375), ("ip", "IP", 100)
        ]:
            tree_aud.heading(col, text=txt)
            tree_aud.column(col, width=w)
        tree_aud.pack(fill="both", expand=True, pady=(6, 0))

        for a in self.auditoria_bd:
            tree_aud.insert("", tk.END, values=(a["fecha"], a["usuario"], a["accion"], a["detalle"], a["ip"]))

    # -------------------- PESTAÑA 4: CREAR USUARIOS INTERNOS --------------------
    def construir_tab_usuarios(self):
        frame = ttk.LabelFrame(self.tab_usuarios, text="  Registrar Nuevo Usuario Administrativo / Secretaría (Solo Admin)  ", padding=22)
        frame.pack(fill="x", padx=60, pady=20)

        campos = [
            ("Nombre de Usuario (Login):", "username", False),
            ("Cédula de Identidad:", "cedula", False),
            ("Nombres:", "nombre", False),
            ("Apellidos:", "apellido", False),
            ("Correo Electrónico:", "email", False),
            ("Contraseña (mín. 6 car.):", "password", True),
        ]

        self.inputs_usr = {}
        for idx, (lbl, key, is_pass) in enumerate(campos):
            ttk.Label(frame, text=lbl, style="Card.TLabel").grid(row=idx, column=0, sticky="w", pady=6)
            ent = ttk.Entry(frame, width=40, show="•" if is_pass else "")
            ent.grid(row=idx, column=1, padx=14, pady=6)
            self.inputs_usr[key] = ent

        ttk.Label(frame, text="Rol del Sistema:", style="Card.TLabel").grid(row=6, column=0, sticky="w", pady=6)
        self.combo_rol_usr = ttk.Combobox(frame, values=["SECRETARIA", "ADMIN"], state="readonly", width=37)
        self.combo_rol_usr.set("SECRETARIA")
        self.combo_rol_usr.grid(row=6, column=1, padx=14, pady=6)

        ttk.Button(frame, text="✔ Crear Usuario del Sistema", style="Success.TButton", command=self.crear_usuario_interno).grid(
            row=7, column=0, columnspan=2, sticky="ew", pady=(18, 0)
        )

    def crear_usuario_interno(self):
        payload = {
            "username": self.inputs_usr["username"].get().strip(),
            "cedula": self.inputs_usr["cedula"].get().strip(),
            "nombre": self.inputs_usr["nombre"].get().strip(),
            "apellido": self.inputs_usr["apellido"].get().strip(),
            "email": self.inputs_usr["email"].get().strip(),
            "password": self.inputs_usr["password"].get().strip(),
            "rol": self.combo_rol_usr.get(),
        }
        resp = self.http.post(f"{API_BASE}/crear-usuario/", json=payload, headers=self.headers(), timeout=5)
        data = resp.json()
        if resp.status_code == 201:
            messagebox.showinfo("Usuario Creado", data["mensaje"])
            for ent in self.inputs_usr.values():
                ent.delete(0, tk.END)
            self.recargar_todo()
        else:
            messagebox.showerror("Error", str(data))

if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaUniversitarioApp(root)
    root.mainloop()
