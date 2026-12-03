import sys
sys.dont_write_bytecode = True

import os
import tkinter as tk
from tkinter import messagebox, ttk

from Recursos import estilo
from Recursos.version import __version__, APP_NAME
from Recursos.conexion import (
    conectar,
    obtener_config_db,
    cerrar_pool_conexiones,
    asegurar_entorno_inicial,
)
from Recursos.Servicios.contexto_sucursal import obtener_sucursal, guardar_sucursal
from Recursos.Servicios.servidor_dialog import (
    abrir_dialogo_config_servidor,
    texto_estado_servidor_db,
)
from Recursos.Servicios.logger import obtener_logger

from Recursos.Menus.Usuarios.dbUsuario import dbUsuario
from Recursos.Menus.Usuarios.usuario_view import UsuariosView

from Recursos.Menus.Sucursales.Sucursales_view import SucursalesView
from Recursos.Menus.Sucursales.dbSucursal import dbSucursal
from Recursos.Menus.Clientes.cliente_view import ClientesView
from Recursos.Menus.Productos.producto_view import ProductosView
from Recursos.Menus.Proveedores.proveedor_view import ProveedoresView
from Recursos.Menus.Compras.compra_view import CompraView
from Recursos.Menus.Ventas.venta_view import VentaView
from Recursos.Menus.Reportes.reportes_view import ReportesView
from Recursos.Menus.Facturas.facturas_view import FacturasView

logger = obtener_logger("farmacia.app")
asegurar_entorno_inicial()
ruta = os.path.dirname(os.path.abspath(__file__))
sucursal = obtener_sucursal()


def abrir_sucursal():
    global sucursal
    sucursal = obtener_sucursal()
    return sucursal


# ---------------- LOGIN ----------------
class Login(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"Iniciar Sesión - {APP_NAME} v{__version__}")
        estilo.centrar_ventana(self, 520, 480, maximizar=True)
        self.configure(bg=estilo.backgroundColor)
        estilo.aplicar_tema(self)
        self.protocol("WM_DELETE_WINDOW", self._salir_limpiamente)

        abrir_sucursal()

        # -------- BARRA SUPERIOR --------
        estilo.crear_encabezado(self, f"FARMACIA CUCEI  v{__version__}", "Acceso al Sistema de Gestión")

        # -------- CONTENEDOR PARA CENTRAR LA TARJETA EN PANTALLA COMPLETA --------
        wrapper = tk.Frame(self, bg=estilo.backgroundColor)
        wrapper.pack(fill=tk.BOTH, expand=True)

        card = tk.Frame(wrapper, bg=estilo.surfaceColor, bd=1, relief="solid", padx=32, pady=24)
        card.place(relx=0.5, rely=0.49, anchor="center", width=510)

        top_row = tk.Frame(card, bg=estilo.surfaceColor)
        top_row.pack(fill=tk.X, pady=(0, 12))

        try:
            ruta_logo = os.path.join(ruta, "Recursos", "Logo.png")
            self.logo_img = tk.PhotoImage(file=ruta_logo).subsample(10, 10)
            tk.Label(top_row, image=self.logo_img, bg=estilo.surfaceColor).pack(side=tk.LEFT, padx=(0, 14))
        except Exception:
            pass

        title_box = tk.Frame(top_row, bg=estilo.surfaceColor)
        title_box.pack(side=tk.LEFT, fill=tk.X)
        tk.Label(
            title_box,
            text="Bienvenido",
            bg=estilo.surfaceColor,
            fg=estilo.textColor,
            font=("Segoe UI", 18, "bold"),
            anchor="w",
        ).pack(fill=tk.X)
        tk.Label(
            title_box,
            text="Ingresa tus credenciales para acceder al sistema",
            bg=estilo.surfaceColor,
            fg=estilo.mutedTextColor,
            font=("Segoe UI", 9),
            anchor="w",
        ).pack(fill=tk.X)

        # -------- INDICADOR DE SERVIDOR ACTIVO (LOCAL / PINGGY) --------
        srv_bar = tk.Frame(card, bg="#eff6ff", bd=1, relief="solid", padx=10, pady=6)
        srv_bar.pack(fill=tk.X, pady=(0, 12))

        self.lbl_servidor_actual = tk.Label(
            srv_bar,
            text=texto_estado_servidor_db(),
            bg="#eff6ff",
            fg="#1e3a8a",
            font=("Segoe UI", 8, "bold"),
            anchor="w",
        )
        self.lbl_servidor_actual.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Button(
            srv_bar,
            text="Configurar Servidor / Pinggy",
            bg="#2563eb",
            fg="white",
            relief="flat",
            font=("Segoe UI", 8, "bold"),
            padx=8,
            pady=2,
            command=self.abrir_config_servidor,
        ).pack(side=tk.RIGHT)

        # -------- FORMULARIO --------
        form = tk.Frame(card, bg=estilo.surfaceColor)
        form.pack(fill=tk.X, pady=4)
        form.columnconfigure(1, weight=1)

        tk.Label(form, text="Sucursal activa:", bg=estilo.surfaceColor, fg=estilo.mutedTextColor, font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 8))
        self.db_suc = dbSucursal()
        self.lista_sucursales = []
        self.cmb_sucursal_login = ttk.Combobox(form, state="readonly", width=36)
        self.cmb_sucursal_login.grid(row=0, column=1, sticky="ew", pady=(0, 8), padx=(10, 0))
        self.cmb_sucursal_login.bind("<<ComboboxSelected>>", self._cambiar_sucursal_desde_login)
        self.cmb_sucursal_login["values"] = [f"{sucursal['id']} - {sucursal['direccion']}"]
        self.cmb_sucursal_login.set(f"{sucursal['id']} - {sucursal['direccion']}")
        self.after(80, self._recargar_sucursales_login)

        tk.Label(form, text="Usuario:", bg=estilo.surfaceColor, fg=estilo.textColor, font=("Segoe UI", 10, "bold")).grid(row=1, column=0, sticky="w", pady=8)
        self.user = ttk.Entry(form, width=38)
        self.user.grid(row=1, column=1, sticky="ew", pady=8, padx=(10, 0))
        self.user.bind("<Return>", lambda e: self.passw.focus_set())

        tk.Label(form, text="Contraseña:", bg=estilo.surfaceColor, fg=estilo.textColor, font=("Segoe UI", 10, "bold")).grid(row=2, column=0, sticky="w", pady=8)

        pass_frame = tk.Frame(form, bg=estilo.surfaceColor)
        pass_frame.grid(row=2, column=1, sticky="ew", pady=8, padx=(10, 0))
        self.passw = ttk.Entry(pass_frame, width=30, show="*")
        self.passw.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.passw.bind("<Return>", lambda e: self.login())

        self.mostrar_pwd = False
        self.btn_ver_pwd = tk.Button(
            pass_frame,
            text="Ver",
            bg="#e2e8f0",
            fg=estilo.textColor,
            relief="flat",
            font=("Segoe UI", 8, "bold"),
            padx=8,
            command=self._alternar_password,
        )
        self.btn_ver_pwd.pack(side=tk.RIGHT, padx=(6, 0))

        # -------- BOTÓN Y ESTADO --------
        self.lbl_estado = tk.Label(
            card,
            text="",
            bg=estilo.surfaceColor,
            fg=estilo.buttonColor,
            font=("Segoe UI", 9, "bold"),
        )
        self.lbl_estado.pack(pady=(6, 4))

        self.btn_ingresar = ttk.Button(
            card,
            text="Iniciar Sesión (Enter)",
            style="BotonesEstilo.TButton",
            command=self.login,
        )
        self.btn_ingresar.pack(fill=tk.X, pady=(4, 0), ipady=3)

        self.user.focus_set()

    def _salir_limpiamente(self):
        cerrar_pool_conexiones()
        self.destroy()

    def _recargar_sucursales_login(self):
        global sucursal
        self.lbl_servidor_actual.config(text=texto_estado_servidor_db())
        self.lista_sucursales = self.db_suc.obtenerSucursales()
        if self.lista_sucursales:
            ids = [s["id"] for s in self.lista_sucursales]
            if sucursal.get("id") not in ids:
                sucursal = guardar_sucursal(self.lista_sucursales[0])
            opciones_suc = [f"{s['id']} - {s['direccion']}" for s in self.lista_sucursales]
        else:
            opciones_suc = [f"{sucursal['id']} - {sucursal['direccion']}"]
        self.cmb_sucursal_login["values"] = opciones_suc
        self.cmb_sucursal_login.set(f"{sucursal['id']} - {sucursal['direccion']}")

        # Si la base de datos es nueva y no tiene ningún usuario registrado, ofrecer asistente seguro de primer inicio
        try:
            db_u = dbUsuario()
            if db_u.contar_usuarios() == 0:
                self._abrir_asistente_primer_admin()
        except Exception:
            pass

    def _abrir_asistente_primer_admin(self):
        """Asistente seguro de primer inicio cuando la tabla `usuarios` está vacía (reemplaza backdoors)."""
        dlg = tk.Toplevel(self)
        dlg.title("Configuración Inicial - Crear Primer Administrador")
        estilo.centrar_ventana(dlg, 480, 360, maximizar=False)
        dlg.configure(bg=estilo.backgroundColor)
        dlg.transient(self)
        dlg.grab_set()

        estilo.crear_encabezado(dlg, "Primer Inicio del Sistema", "Crear cuenta de Administrador")

        card = tk.Frame(dlg, bg=estilo.surfaceColor, bd=1, relief="solid", padx=20, pady=16)
        card.pack(fill=tk.BOTH, expand=True, padx=16, pady=14)
        card.columnconfigure(1, weight=1)

        tk.Label(
            card,
            text="No se detectaron usuarios en la base de datos.\nCrea el primer usuario Administrador para comenzar:",
            bg=estilo.surfaceColor,
            fg=estilo.mutedTextColor,
            font=("Segoe UI", 9),
            justify=tk.LEFT,
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        tk.Label(card, text="Nombre Completo *:", bg=estilo.surfaceColor, fg=estilo.textColor, font=("Segoe UI", 9, "bold")).grid(row=1, column=0, sticky="w", pady=4)
        ent_nom = ttk.Entry(card, width=28)
        ent_nom.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=4)

        tk.Label(card, text="Usuario (Login) *:", bg=estilo.surfaceColor, fg=estilo.textColor, font=("Segoe UI", 9, "bold")).grid(row=2, column=0, sticky="w", pady=4)
        ent_usr = ttk.Entry(card, width=28)
        ent_usr.grid(row=2, column=1, sticky="ew", padx=(8, 0), pady=4)

        tk.Label(card, text="Contraseña (mín. 4) *:", bg=estilo.surfaceColor, fg=estilo.textColor, font=("Segoe UI", 9, "bold")).grid(row=3, column=0, sticky="w", pady=4)
        ent_pwd = ttk.Entry(card, width=28, show="*")
        ent_pwd.grid(row=3, column=1, sticky="ew", padx=(8, 0), pady=4)

        tk.Label(card, text="Dirección Sucursal #1:", bg=estilo.surfaceColor, fg=estilo.textColor, font=("Segoe UI", 9, "bold")).grid(row=4, column=0, sticky="w", pady=4)
        ent_suc = ttk.Entry(card, width=28)
        ent_suc.insert(0, "Blvd. Gral. Marcelino García Barragán 1421, 44430 Guadalajara, Jal.")
        ent_suc.grid(row=4, column=1, sticky="ew", padx=(8, 0), pady=4)

        def _crear_admin():
            nom = ent_nom.get().strip()
            usr = ent_usr.get().strip()
            pwd = ent_pwd.get().strip()
            dir_suc = ent_suc.get().strip() or "Sucursal Principal"

            if not nom or not usr or len(pwd) < 4:
                messagebox.showwarning("Validación", "Complete nombre, usuario y una contraseña de al menos 4 caracteres.", parent=dlg)
                return

            sucs = self.db_suc.obtenerSucursales()
            if not sucs:
                self.db_suc.insertar(dir_suc)
                sucs = self.db_suc.obtenerSucursales()
            suc_id = sucs[0]["id"] if sucs else 1
            if sucs:
                guardar_sucursal(sucs[0])

            ok, msg = dbUsuario().insertar(nom, usr, pwd, "Administrador", suc_id)
            if ok:
                messagebox.showinfo("Listo", f"Administrador '{usr}' creado correctamente.\nAhora puedes iniciar sesión.", parent=dlg)
                self._recargar_sucursales_login()
                self.user.delete(0, tk.END)
                self.user.insert(0, usr)
                dlg.destroy()
            else:
                messagebox.showerror("Error", msg, parent=dlg)

        ttk.Button(
            card,
            text="Crear Administrador Inicial",
            style="BotonesAceptar.TButton",
            command=_crear_admin,
        ).grid(row=5, column=0, columnspan=2, sticky="ew", pady=(14, 0))

    def abrir_config_servidor(self):
        abrir_dialogo_config_servidor(self, on_success_callback=self._recargar_sucursales_login)

    def _alternar_password(self):
        self.mostrar_pwd = not self.mostrar_pwd
        self.passw.config(show="" if self.mostrar_pwd else "*")
        self.btn_ver_pwd.config(text="Ocultar" if self.mostrar_pwd else "Ver")

    def _cambiar_sucursal_desde_login(self, event=None):
        global sucursal
        sel = self.cmb_sucursal_login.get()
        if " - " in sel:
            try:
                id_sel = int(sel.split(" - ")[0].strip())
                for s in self.lista_sucursales:
                    if s["id"] == id_sel:
                        sucursal = guardar_sucursal(s)
                        break
            except ValueError:
                pass

    def login(self):
        usuario = self.user.get().strip()
        password = self.passw.get().strip()

        if usuario == "" or password == "":
            messagebox.showwarning("Campos incompletos", "Por favor ingresa tu usuario y contraseña.", parent=self)
            return

        self._cambiar_sucursal_desde_login()
        self.lbl_estado.config(text="Verificando credenciales...")
        self.btn_ingresar.config(state="disabled")
        self.update_idletasks()

        try:
            con = conectar()
            if con:
                con.close()
        except Exception as e:
            self.lbl_estado.config(text="")
            self.btn_ingresar.config(state="normal")
            cfg = obtener_config_db()
            logger.error("Error de conexión en login hacia %s:%s: %s", cfg["host"], cfg["port"], e)
            messagebox.showerror(
                title="Error de conexión",
                message=(
                    f"No se pudo conectar con el servidor MySQL en {cfg['host']}:{cfg['port']}.\n\n"
                    "• Si estás en modo local, verifica que XAMPP/MySQL esté activo.\n"
                    "• Si te conectas por Pinggy, haz clic en 'Configurar Servidor / Pinggy' y pega el nuevo enlace."
                ),
                parent=self,
            )
            return

        abrir_sucursal()
        db = dbUsuario()
        resultado = db.login(usuario, password, sucursal["id"])

        # Modo demo desactivado por defecto en producción v1.0 (solo si ALLOW_DEMO_ADMIN=true en .env)
        allow_demo = os.getenv("ALLOW_DEMO_ADMIN", "false").strip().lower() == "true"
        if resultado is None and allow_demo and usuario == "admin" and password == "123":
            logger.warning("Inicio de sesión mediante cuenta demo habilitada explícitamente en .env.")
            resultado = {"id": 0, "nombre": "Administrador (Modo Demo)", "rol": "Admin"}

        if resultado is None:
            self.lbl_estado.config(text="")
            self.btn_ingresar.config(state="normal")
            logger.warning("Intento de login fallido para usuario '%s' en sucursal %s.", usuario, sucursal.get("id"))
            messagebox.showerror(
                "Acceso denegado",
                "Usuario, contraseña o sucursal incorrectos.\nVerifique que la sucursal seleccionada corresponda a su usuario.",
                parent=self,
            )
        else:
            logger.info("Inicio de sesión exitoso: '%s' (Rol=%s, Sucursal=%s).", resultado["nombre"], resultado["rol"], sucursal.get("id"))
            self.destroy()
            App(resultado).mainloop()


# ---------------- MENU PRINCIPAL ----------------
class App(tk.Tk):
    def __init__(self, sesion):
        super().__init__()

        abrir_sucursal()
        self.sesion = sesion
        rol = sesion["rol"]
        nombre = sesion["nombre"]

        self.title(f"Panel Principal - {APP_NAME} v{__version__} | {nombre} ({rol})")
        estilo.centrar_ventana(self, 1100, 720, maximizar=True)
        self.configure(bg=estilo.backgroundColor)
        estilo.aplicar_tema(self)
        self.protocol("WM_DELETE_WINDOW", self._salir_limpiamente)

        global sucursal

        # -------- BARRA SUPERIOR INSTITUCIONAL --------
        header = tk.Frame(self, bg=estilo.headerColor, height=68)
        header.pack(fill=tk.X, side=tk.TOP)
        header.pack_propagate(False)

        left_hdr = tk.Frame(header, bg=estilo.headerColor)
        left_hdr.pack(side=tk.LEFT, padx=18)

        try:
            ruta_logo = os.path.join(ruta, "Recursos", "Logo.png")
            self.logo_img = tk.PhotoImage(file=ruta_logo).subsample(12, 12)
            tk.Label(left_hdr, image=self.logo_img, bg=estilo.headerColor).pack(side=tk.LEFT, padx=(0, 12))
        except Exception:
            pass

        titles = tk.Frame(left_hdr, bg=estilo.headerColor)
        titles.pack(side=tk.LEFT)
        tk.Label(
            titles,
            text=f"SISTEMA DE GESTIÓN FARMACIA CUCEI  v{__version__}",
            bg=estilo.headerColor,
            fg="white",
            font=("Segoe UI", 15, "bold"),
            anchor="w",
        ).pack(fill=tk.X)

        self.lbl_subtitulo_header = tk.Label(
            titles,
            text=self._texto_subtitulo_header(),
            bg=estilo.headerColor,
            fg="#bfdbfe",
            font=("Segoe UI", 10),
            anchor="w",
        )
        self.lbl_subtitulo_header.pack(fill=tk.X)

        ttk.Button(
            header,
            text="Cerrar Sesión",
            style="BotonesRechazar.TButton",
            command=self.cerrar_sesion,
        ).pack(side=tk.RIGHT, padx=18, pady=14)

        ttk.Button(
            header,
            text="Túnel Pinggy (Ctrl+P)",
            style="BotonesEstilo.TButton",
            command=self.abrir_config_tunel_menu,
        ).pack(side=tk.RIGHT, padx=(0, 8), pady=14)

        ttk.Button(
            header,
            text="Atajos (F12)",
            style="BotonesEstilo.TButton",
            command=lambda: estilo.mostrar_ayuda_atajos(self),
        ).pack(side=tk.RIGHT, padx=(0, 8), pady=14)

        # -------- BARRA DE SUCURSAL Y SERVIDOR ACTIVO --------
        suc_bar = tk.Frame(self, bg=estilo.surfaceColor, bd=1, relief="solid", padx=16, pady=10)
        suc_bar.pack(fill=tk.X, padx=24, pady=(16, 10))

        tk.Label(
            suc_bar,
            text="Sucursal Activa:",
            bg=estilo.surfaceColor,
            fg=estilo.textColor,
            font=("Segoe UI", 10, "bold"),
        ).pack(side=tk.LEFT, padx=(0, 10))

        self.db_suc = dbSucursal()
        self.sucursales = self.db_suc.obtenerSucursales()
        self.sucursales_arreglo = []

        ids_existentes = [s["id"] for s in self.sucursales]
        if self.sucursales and sucursal.get("id") not in ids_existentes:
            sucursal = guardar_sucursal(self.sucursales[0])

        for sucursal_ in self.sucursales:
            self.sucursales_arreglo.append(f"{sucursal_['id']} - {sucursal_['direccion']}")

        self.sucursal_combo = ttk.Combobox(suc_bar, width=52, values=self.sucursales_arreglo, state="readonly")
        self.sucursal_combo.pack(side=tk.LEFT, padx=(0, 12))
        self.sucursal_combo.set(f"{sucursal['id']} - {sucursal['direccion']}")
        self.sucursal_combo.bind("<<ComboboxSelected>>", self.seleccionarSucursal)

        self.lbl_badge_servidor = tk.Label(
            suc_bar,
            text=texto_estado_servidor_db(),
            bg="#dbeafe",
            fg="#1e3a8a",
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=4,
        )
        self.lbl_badge_servidor.pack(side=tk.LEFT, padx=(4, 10))

        ttk.Button(
            suc_bar,
            text="Cambiar Túnel / BD",
            style="BotonesEstilo.TButton",
            command=self.abrir_config_tunel_menu,
        ).pack(side=tk.RIGHT, padx=(6, 0))

        if rol in ("Admin", "Administrador"):
            ttk.Button(
                suc_bar,
                text="Administrar Sucursales",
                style="BotonesEstilo.TButton",
                command=self.abrir_sucursales,
            ).pack(side=tk.RIGHT)

        # -------- PANEL DE MÓDULOS (GRID DE TARJETAS EN 2 COLUMNAS EXPANDIBLE) --------
        contenedor = tk.Frame(self, bg=estilo.backgroundColor)
        contenedor.pack(fill=tk.BOTH, expand=True, padx=24, pady=8)
        contenedor.columnconfigure(0, weight=1)
        contenedor.columnconfigure(1, weight=1)

        modulos = [
            ("Punto de Venta (POS)", "Buscador rápido, forma de pago, cálculo de cambio, descuentos por puntos y Asistente IA", self.abrir_ventas),
            ("Gestión de Clientes", "Directorio de clientes, RFC, contacto y programa de puntos", self.abrir_clientes),
        ]

        if rol != "Vendedor":
            modulos.extend([
                ("Inventario de Productos", "Catálogo por sucursal, control de precios, recetas y alertas de stock bajo", self.abrir_productos),
                ("Compras a Proveedor", "Generar órdenes de reabastecimiento y envío automático por correo", self.abrir_compras),
                ("Historial de Facturas", "Consultar, abrir y reimprimir facturas CFDI 4.0 de ventas y compras", self.abrir_facturas),
                ("Centro de Reportes", "Corte de Caja diario, balance por fechas, productos más vendidos y exportar CSV", self.abrir_reportes),
            ])
            if rol in ("Admin", "Administrador"):
                modulos.extend([
                    ("Directorio de Proveedores", "Administrar proveedores, teléfonos, correos y direcciones de entrega", self.abrir_proveedores),
                    ("Usuarios y Permisos", "Gestionar cuentas de empleados, contraseñas seguras SHA-256 y asignación de sucursal", self.abrir_usuarios),
                ])

        num_filas = (len(modulos) + 1) // 2
        for r in range(num_filas):
            contenedor.rowconfigure(r, weight=1)

        for idx, (titulo_mod, desc_mod, comando_mod) in enumerate(modulos):
            fila = idx // 2
            col = idx % 2
            self._crear_tarjeta_modulo(contenedor, fila, col, titulo_mod, desc_mod, comando_mod)

        # -------- BARRA DE ESTADO INFERIOR --------
        footer = tk.Frame(self, bg="#dbeafe", height=32)
        footer.pack(fill=tk.X, side=tk.BOTTOM)
        tk.Label(
            footer,
            text=f"{APP_NAME} v{__version__}  |  Atajos rápidos: F1-F9 Módulos  •  Ctrl+P Túnel Pinggy  •  F12 Guía de Atajos  •  Esc Volver",
            bg="#dbeafe",
            fg="#1e3a8a",
            font=("Segoe UI", 9, "bold"),
        ).pack(pady=6)

        estilo.registrar_atajos_navegacion(self, self)

    def _salir_limpiamente(self):
        logger.info("Cierre de aplicación solicitado por el usuario '%s'.", self.sesion.get("nombre"))
        cerrar_pool_conexiones()
        self.destroy()

    def _texto_subtitulo_header(self):
        cfg_db = obtener_config_db()
        return f"Sesión activa: {self.sesion['nombre']}  |  Rol: {self.sesion['rol']}  |  Servidor BD: {cfg_db['host']}:{cfg_db['port']}"

    def abrir_config_tunel_menu(self):
        ventanas_abiertas = [w for w in self.children.values() if isinstance(w, tk.Toplevel) and w.winfo_exists()]
        parent = ventanas_abiertas[-1] if ventanas_abiertas else self

        def _al_cambiar_servidor():
            self.lbl_subtitulo_header.config(text=self._texto_subtitulo_header())
            self.lbl_badge_servidor.config(text=texto_estado_servidor_db())
            self._refrescar_combo_sucursales()

        abrir_dialogo_config_servidor(parent, on_success_callback=_al_cambiar_servidor)

    def obtener_rutas_navegacion(self):
        rol = self.sesion.get("rol", "Vendedor")
        rutas = [
            ("Ventas (POS)", "VentaView", self.abrir_ventas),
            ("Clientes", "ClientesView", self.abrir_clientes),
        ]
        if rol != "Vendedor":
            rutas.extend([
                ("Productos", "ProductosView", self.abrir_productos),
                ("Compras", "CompraView", self.abrir_compras),
                ("Facturas", "FacturasView", self.abrir_facturas),
                ("Reportes", "ReportesView", self.abrir_reportes),
            ])
            if rol in ("Admin", "Administrador"):
                rutas.extend([
                    ("Proveedores", "ProveedoresView", self.abrir_proveedores),
                    ("Usuarios", "UsuariosView", self.abrir_usuarios),
                    ("Sucursales", "SucursalesView", self.abrir_sucursales),
                ])
        return rutas

    def _crear_tarjeta_modulo(self, parent, fila, col, titulo, descripcion, comando):
        card = tk.Frame(parent, bg=estilo.surfaceColor, bd=1, relief="solid", padx=18, pady=14)
        card.grid(row=fila, column=col, padx=10, pady=8, sticky="nsew")

        lbl_t = tk.Label(
            card,
            text=titulo,
            bg=estilo.surfaceColor,
            fg=estilo.headerColor,
            font=("Segoe UI", 13, "bold"),
            anchor="w",
        )
        lbl_t.pack(fill=tk.X)

        lbl_d = tk.Label(
            card,
            text=descripcion,
            bg=estilo.surfaceColor,
            fg=estilo.mutedTextColor,
            font=("Segoe UI", 10),
            anchor="w",
            justify=tk.LEFT,
            wraplength=460,
        )
        lbl_d.pack(fill=tk.X, pady=(4, 10))

        btn = ttk.Button(
            card,
            text=f"Abrir {titulo.split(' ')[0]}",
            style="BotonesEstilo.TButton",
            command=comando,
        )
        btn.pack(anchor="e", side=tk.BOTTOM)

    def seleccionarSucursal(self, event=None):
        seleccion_txt = self.sucursal_combo.get().strip()
        if " - " not in seleccion_txt:
            return
        try:
            id_seleccionado = int(seleccion_txt.split(" - ")[0].strip())
        except ValueError:
            return

        if id_seleccionado == sucursal.get("id"):
            return

        if messagebox.askyesno(
            title="Cambiar de Sucursal",
            message="¿Está seguro que desea cambiar de sucursal? Se cerrará su sesión actual.",
            parent=self,
        ):
            for sucursal_ in self.sucursales:
                if sucursal_["id"] == id_seleccionado:
                    guardar_sucursal(sucursal_)
                    break

            self.destroy()
            Login().mainloop()
        else:
            self.sucursal_combo.set(f"{sucursal['id']} - {sucursal['direccion']}")

    def cerrar_sesion(self):
        if messagebox.askyesno("Cerrar Sesión", "¿Desea cerrar la sesión actual?", parent=self):
            logger.info("Sesión cerrada para '%s'.", self.sesion.get("nombre"))
            self.destroy()
            Login().mainloop()

    def _refrescar_combo_sucursales(self):
        global sucursal
        abrir_sucursal()
        self.sucursales = self.db_suc.obtenerSucursales()
        if self.sucursales:
            ids = [s["id"] for s in self.sucursales]
            if sucursal.get("id") not in ids:
                sucursal = guardar_sucursal(self.sucursales[0])
            self.sucursales_arreglo = [f"{s['id']} - {s['direccion']}" for s in self.sucursales]
        else:
            self.sucursales_arreglo = [f"{sucursal['id']} - {sucursal['direccion']}"]
        self.sucursal_combo["values"] = self.sucursales_arreglo
        self.sucursal_combo.set(f"{sucursal['id']} - {sucursal['direccion']}")

    def _cambiar_pestana(self, clase_vista, *args, **kwargs):
        ventanas_abiertas = [w for w in self.children.values() if isinstance(w, tk.Toplevel) and w.winfo_exists()]
        for w in ventanas_abiertas:
            if isinstance(w, clase_vista):
                estilo.maximizar_ventana(w)
                w.lift()
                w.focus_force()
                return w

        for w in ventanas_abiertas:
            w.destroy()

        nueva = clase_vista(*args, **kwargs)
        estilo.maximizar_ventana(nueva)
        nueva.lift()
        nueva.focus_force()
        return nueva

    # -------- VENTANAS --------
    def abrir_sucursales(self):
        ventana = self._cambiar_pestana(SucursalesView, sucursal=sucursal, ruta=ruta, master=self)
        if ventana:
            ventana.bind("<Destroy>", lambda e: self.after(50, self._refrescar_combo_sucursales), add="+")

    def abrir_clientes(self):
        self._cambiar_pestana(ClientesView, self)

    def abrir_productos(self):
        self._cambiar_pestana(ProductosView, self)

    def abrir_proveedores(self):
        self._cambiar_pestana(ProveedoresView, self)

    def abrir_compras(self):
        self._cambiar_pestana(CompraView, self)

    def abrir_ventas(self):
        self._cambiar_pestana(VentaView, self)

    def abrir_reportes(self):
        self._cambiar_pestana(ReportesView, self)

    def abrir_facturas(self):
        self._cambiar_pestana(FacturasView, self)

    def abrir_usuarios(self):
        self._cambiar_pestana(UsuariosView, self)


# ---------------- MAIN ----------------
if __name__ == "__main__":
    Login().mainloop()
