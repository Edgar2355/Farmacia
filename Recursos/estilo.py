# Sistema de Diseño, Tema Visual y Atajos Globales de Teclado - Farmacia CUCEI
# Paleta moderna, accesible (alto contraste WCAG AA) y ergonómica para punto de venta
import sys
import tkinter as tk
from tkinter import ttk

backgroundColor = "#eef6f9"       # Azul hielo suave (reduce fatiga visual)
surfaceColor = "#ffffff"          # Blanco puro para tarjetas, paneles y tablas
headerColor = "#0d3b66"           # Azul marino institucional para barras superiores
textColor = "#1e293b"             # Gris pizarra oscuro para texto principal
mutedTextColor = "#64748b"        # Gris medio para subtítulos y etiquetas secundarias

buttonColor = "#1d4ed8"           # Azul primario (Alto contraste con texto blanco)
buttonHoverColor = "#1e40af"

OkButtonColor = "#15803d"         # Verde esmeralda oscuro (Legible con texto blanco)
OkButtonHover = "#166534"

CancelButtonColor = "#dc2626"     # Rojo carmesí (Acciones destructivas)
CancelButtonHover = "#b91c1c"

WarningColor = "#fef3c7"          # Fondo ámbar suave para avisos
DangerRowBg = "#fee2e2"           # Fondo rojo suave para alertas de stock bajo
DangerRowFg = "#991b1b"           # Texto rojo oscuro para alertas de stock bajo

# Catálogo de atajos globales documentados para la ventana de ayuda (F12) y el Manual de Usuario
CATALOGO_ATAJOS = [
    ("Navegación Global", "F1", "Abrir Punto de Venta (POS)"),
    ("Navegación Global", "F2", "Abrir Gestión de Clientes"),
    ("Navegación Global", "F3", "Abrir Inventario de Productos (Gerente/Admin)"),
    ("Navegación Global", "F4", "Abrir Compras a Proveedor (Gerente/Admin)"),
    ("Navegación Global", "F5", "Abrir Historial y Visor de Facturas (Gerente/Admin)"),
    ("Navegación Global", "F6", "Abrir Centro de Reportes y Corte de Caja (Gerente/Admin)"),
    ("Navegación Global", "F7", "Abrir Directorio de Proveedores (Admin)"),
    ("Navegación Global", "F8", "Abrir Gestión de Usuarios y Roles (Admin)"),
    ("Navegación Global", "F9", "Abrir Administración de Sucursales (Admin)"),
    ("Navegación Global", "Ctrl + P", "Configurar / Cambiar Túnel Pinggy.io o Servidor BD"),
    ("Navegación Global", "F12", "Mostrar esta ventana de ayuda de Atajos de Teclado"),
    ("Navegación Global", "Esc", "Cerrar la pestaña actual y regresar al Menú Principal"),
    ("Acciones de Módulo", "Ctrl + F", "Enfocar el campo de búsqueda / filtro rápido"),
    ("Acciones de Módulo", "Ctrl + S / Ctrl + Enter", "Guardar formulario, cobrar venta o exportar reporte CSV"),
    ("Acciones de Módulo", "Ctrl + L", "Limpiar formulario o vaciar carrito actual"),
    ("Punto de Venta / Compras", "Enter (en Cantidad)", "Añadir el producto seleccionado al carrito"),
    ("Punto de Venta / Compras", "Supr (Delete)", "Quitar el producto seleccionado del carrito"),
    ("Punto de Venta (POS)", "Ctrl + G", "Seleccionar cliente rápido 'Público en General'"),
    ("Punto de Venta (POS)", "Ctrl + I", "Abrir Asistente Farmacéutico IA (Gemini)"),
    ("Historial de Facturas", "Doble clic / Enter", "Abrir o reimprimir el PDF CFDI 4.0 seleccionado"),
]

buttonstyle = {
    "background": buttonColor,
    "foreground": "white",
    "font": ("Segoe UI", 10, "bold"),
    "padding": (10, 5),
}

buttonmap = {
    "background": [("active", buttonHoverColor), ("disabled", "#94a3b8")],
    "foreground": [("active", "#ffffff"), ("disabled", "#e2e8f0")],
    "bordercolor": [("!active", buttonColor), ("active", buttonHoverColor)],
    "relief": [("pressed", "sunken"), ("!pressed", "flat")],
}

buttonstyle_aceptar = {
    "background": OkButtonColor,
    "foreground": "white",
    "font": ("Segoe UI", 10, "bold"),
    "padding": (10, 5),
}

buttonmap_aceptar = {
    "background": [("active", OkButtonHover), ("disabled", "#94a3b8")],
    "foreground": [("active", "#ffffff"), ("disabled", "#e2e8f0")],
    "bordercolor": [("!active", OkButtonColor), ("active", OkButtonHover)],
    "relief": [("pressed", "sunken"), ("!pressed", "flat")],
}

buttonstyle_rechazar = {
    "background": CancelButtonColor,
    "foreground": "white",
    "font": ("Segoe UI", 10, "bold"),
    "padding": (10, 5),
}

buttonmap_rechazar = {
    "background": [("active", CancelButtonHover), ("disabled", "#94a3b8")],
    "foreground": [("active", "#ffffff"), ("disabled", "#e2e8f0")],
    "bordercolor": [("!active", CancelButtonColor), ("active", CancelButtonHover)],
    "relief": [("pressed", "sunken"), ("!pressed", "flat")],
}


def maximizar_ventana(ventana, ancho_base=1100, alto_base=720):
    """Abre cualquier ventana Tk o Toplevel en formato de ventana completa (compatible con Windows, Linux y macOS)."""
    ventana.resizable(True, True)
    ventana.update_idletasks()
    sw = ventana.winfo_screenwidth()
    sh = ventana.winfo_screenheight()
    x = max(0, (sw - ancho_base) // 2)
    y = max(0, (sh - alto_base) // 2)
    ventana.geometry(f"{ancho_base}x{alto_base}+{x}+{y}")

    if sys.platform.startswith("linux"):
        try:
            ventana.attributes("-zoomed", True)
            return
        except Exception:
            pass

    try:
        ventana.state("zoomed")
        return
    except Exception:
        pass

    try:
        ventana.attributes("-zoomed", True)
    except Exception:
        ventana.geometry(f"{sw}x{sh}+0+0")


def centrar_ventana(ventana, ancho, alto, maximizar=True):
    """
    Si maximizar=True (por defecto para el menú y todas las pestañas de la app),
    muestra la ventana en formato ventana completa ('zoomed').
    Si maximizar=False (ej. diálogos pequeños), la centra con el tamaño indicado.
    """
    if maximizar:
        maximizar_ventana(ventana, ancho, alto)
        return
    ventana.update_idletasks()
    sw = ventana.winfo_screenwidth()
    sh = ventana.winfo_screenheight()
    x = max(0, (sw - ancho) // 2)
    y = max(0, (sh - alto) // 2)
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")


def aplicar_tema(ventana):
    """Configura los estilos ttk unificados (botones, tablas Treeview, entradas y etiquetas)."""
    style = ttk.Style(ventana)
    style.theme_use("clam")

    style.configure("TLabel", background=backgroundColor, foreground=textColor, font=("Segoe UI", 10))
    style.configure("Header.TLabel", background=headerColor, foreground="white", font=("Segoe UI", 14, "bold"))
    style.configure("SubHeader.TLabel", background=headerColor, foreground="#cbd5e1", font=("Segoe UI", 9))
    style.configure("Card.TFrame", background=surfaceColor, relief="solid", borderwidth=1)

    style.configure("BotonesEstilo.TButton", **buttonstyle)
    style.map("BotonesEstilo.TButton", **buttonmap)

    style.configure("BotonesAceptar.TButton", **buttonstyle_aceptar)
    style.map("BotonesAceptar.TButton", **buttonmap_aceptar)

    style.configure("BotonesRechazar.TButton", **buttonstyle_rechazar)
    style.map("BotonesRechazar.TButton", **buttonmap_rechazar)

    nav_btn = {
        "background": "#1e3a8a",
        "foreground": "#e2e8f0",
        "font": ("Segoe UI", 9, "bold"),
        "padding": (8, 4),
    }
    style.configure("NavTab.TButton", **nav_btn)
    style.map(
        "NavTab.TButton",
        background=[("active", "#2563eb"), ("disabled", "#0f172a")],
        foreground=[("active", "#ffffff")],
        relief=[("pressed", "sunken"), ("!pressed", "flat")],
    )

    nav_active = {
        "background": "#2563eb",
        "foreground": "#ffffff",
        "font": ("Segoe UI", 9, "bold"),
        "padding": (8, 4),
    }
    style.configure("NavTabActive.TButton", **nav_active)
    style.map("NavTabActive.TButton", background=[("active", "#1d4ed8")])

    menu_btn = dict(buttonstyle)
    menu_btn["font"] = ("Segoe UI", 12, "bold")
    menu_btn["padding"] = (12, 8)
    style.configure("MenuPrincipal.TButton", **menu_btn)
    style.map("MenuPrincipal.TButton", **buttonmap)

    style.configure(
        "Treeview",
        background=surfaceColor,
        fieldbackground=surfaceColor,
        foreground=textColor,
        rowheight=30,
        font=("Segoe UI", 10),
    )
    style.configure(
        "Treeview.Heading",
        background="#dbeafe",
        foreground="#1e3a8a",
        font=("Segoe UI", 10, "bold"),
        padding=(6, 6),
    )
    style.map(
        "Treeview",
        background=[("selected", "#2563eb")],
        foreground=[("selected", "white")],
    )
    return style


def mostrar_ayuda_atajos(parent_window):
    """Abre una ventana flotante con la guía rápida de todos los atajos de teclado (F12)."""
    dlg = tk.Toplevel(parent_window)
    dlg.title("Guía de Atajos de Teclado - Farmacia CUCEI")
    centrar_ventana(dlg, 720, 520, maximizar=False)
    dlg.configure(bg=backgroundColor)
    dlg.transient(parent_window)
    dlg.grab_set()
    dlg.bind("<Escape>", lambda e: dlg.destroy())

    header = tk.Frame(dlg, bg=headerColor, height=50)
    header.pack(fill=tk.X, side=tk.TOP)
    header.pack_propagate(False)
    tk.Label(
        header,
        text="ATAJOS DE TECLADO DEL SISTEMA",
        bg=headerColor,
        fg="white",
        font=("Segoe UI", 13, "bold"),
    ).pack(side=tk.LEFT, padx=16)
    ttk.Button(header, text="Cerrar (Esc)", style="BotonesRechazar.TButton", command=dlg.destroy).pack(side=tk.RIGHT, padx=12, pady=8)

    frame_t = tk.Frame(dlg, bg=surfaceColor, bd=1, relief="solid")
    frame_t.pack(fill=tk.BOTH, expand=True, padx=16, pady=14)

    scroll = ttk.Scrollbar(frame_t, orient=tk.VERTICAL)
    tree = ttk.Treeview(
        frame_t,
        columns=("Seccion", "Atajo", "Descripcion"),
        show="headings",
        yscrollcommand=scroll.set,
    )
    scroll.config(command=tree.yview)
    scroll.pack(side=tk.RIGHT, fill=tk.Y)

    tree.heading("Seccion", text="Ámbito")
    tree.column("Seccion", width=155, anchor=tk.W)
    tree.heading("Atajo", text="Tecla / Combinación")
    tree.column("Atajo", width=155, anchor=tk.CENTER)
    tree.heading("Descripcion", text="Acción")
    tree.column("Descripcion", width=360, anchor=tk.W)

    for seccion, atajo, desc in CATALOGO_ATAJOS:
        tree.insert("", tk.END, values=(seccion, atajo, desc))
    tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)


def registrar_atajos_navegacion(ventana, app_master):
    """
    Vincula los atajos globales de navegación (F1-F9 según permisos del rol,
    F12 para ayuda de atajos y Ctrl+P para configurar Túnel Pinggy/BD).
    """
    if app_master is None or not hasattr(app_master, "obtener_rutas_navegacion"):
        return

    rutas = app_master.obtener_rutas_navegacion()
    for idx, (_etiqueta, _clase, comando) in enumerate(rutas):
        tecla_f = f"<F{idx + 1}>"
        ventana.bind(tecla_f, lambda e, cmd=comando: (cmd(), "break")[1])

    ventana.bind("<F12>", lambda e: (mostrar_ayuda_atajos(ventana), "break")[1])

    if hasattr(app_master, "abrir_config_tunel_menu"):
        ventana.bind("<Control-p>", lambda e: (app_master.abrir_config_tunel_menu(), "break")[1])
        ventana.bind("<Control-P>", lambda e: (app_master.abrir_config_tunel_menu(), "break")[1])


def registrar_atajos_modulo(ventana, on_guardar=None, on_limpiar=None, widget_busqueda=None, extra=None):
    """
    Vincula atajos estándar dentro de cualquier módulo CRUD o POS:
    - Ctrl+S / Ctrl+Enter: Guardar / Confirmar acción principal
    - Ctrl+L: Limpiar formulario / Vaciar carrito
    - Ctrl+F: Enfocar campo de búsqueda/filtro rápido
    - extra: diccionario opcional {evento_tk: callback} (ej. {'<Control-i>': self.chat_ia})
    """
    if callable(on_guardar):
        ventana.bind("<Control-s>", lambda e: (on_guardar(), "break")[1])
        ventana.bind("<Control-S>", lambda e: (on_guardar(), "break")[1])
        ventana.bind("<Control-Return>", lambda e: (on_guardar(), "break")[1])

    if callable(on_limpiar):
        ventana.bind("<Control-l>", lambda e: (on_limpiar(), "break")[1])
        ventana.bind("<Control-L>", lambda e: (on_limpiar(), "break")[1])

    if widget_busqueda is not None:
        def _enfocar_busqueda(event=None):
            widget_busqueda.focus_set()
            try:
                widget_busqueda.selection_range(0, tk.END)
            except Exception:
                pass
            return "break"

        ventana.bind("<Control-f>", _enfocar_busqueda)
        ventana.bind("<Control-F>", _enfocar_busqueda)

    if isinstance(extra, dict):
        for secuencia, callback in extra.items():
            if callable(callback):
                ventana.bind(secuencia, lambda e, cb=callback: (cb(), "break")[1])


def crear_encabezado(ventana, titulo, subtitulo=""):
    """
    Crea una barra superior institucional con título, subtítulo, botón 'Volver al Menú Principal',
    barra de pestañas de navegación rápida con sus teclas F1-F9 y registro automático de atajos globales.
    """
    header = tk.Frame(ventana, bg=headerColor, height=56)
    header.pack(fill=tk.X, side=tk.TOP)
    header.pack_propagate(False)

    lbl_titulo = tk.Label(
        header,
        text=titulo,
        bg=headerColor,
        fg="white",
        font=("Segoe UI", 14, "bold"),
    )
    lbl_titulo.pack(side=tk.LEFT, padx=18, pady=(8, 2))
    header.lbl_titulo = lbl_titulo

    if isinstance(ventana, tk.Toplevel):
        ventana.bind("<Escape>", lambda e: ventana.destroy())
        btn_volver = ttk.Button(
            header,
            text="Volver al Menú (Esc)",
            style="BotonesRechazar.TButton",
            command=ventana.destroy,
        )
        btn_volver.pack(side=tk.RIGHT, padx=16, pady=10)

    if subtitulo:
        lbl_sub = tk.Label(
            header,
            text=subtitulo,
            bg=headerColor,
            fg="#bfdbfe",
            font=("Segoe UI", 9),
        )
        lbl_sub.pack(side=tk.RIGHT, padx=14)

    master = getattr(ventana, "master", None)
    if isinstance(ventana, tk.Toplevel) and master is not None and hasattr(master, "obtener_rutas_navegacion"):
        nav_bar = tk.Frame(ventana, bg="#172554", pady=5, padx=12)
        nav_bar.pack(fill=tk.X, side=tk.TOP)

        tk.Label(
            nav_bar,
            text="Módulos:",
            bg="#172554",
            fg="#93c5fd",
            font=("Segoe UI", 9, "bold"),
        ).pack(side=tk.LEFT, padx=(4, 8))

        nombre_clase_actual = ventana.__class__.__name__
        for idx, (etiqueta_tab, nombre_clase_destino, comando_nav) in enumerate(master.obtener_rutas_navegacion()):
            es_actual = (nombre_clase_actual == nombre_clase_destino)
            estilo_btn = "NavTabActive.TButton" if es_actual else "NavTab.TButton"
            btn_tab = ttk.Button(
                nav_bar,
                text=f"F{idx + 1} {etiqueta_tab}",
                style=estilo_btn,
                command=(lambda: None) if es_actual else comando_nav,
            )
            btn_tab.pack(side=tk.LEFT, padx=2)

        ttk.Button(
            nav_bar,
            text="F12 Atajos",
            style="NavTab.TButton",
            command=lambda: mostrar_ayuda_atajos(ventana),
        ).pack(side=tk.RIGHT, padx=3)

        if hasattr(master, "abrir_config_tunel_menu"):
            ttk.Button(
                nav_bar,
                text="Ctrl+P Túnel BD",
                style="NavTab.TButton",
                command=master.abrir_config_tunel_menu,
            ).pack(side=tk.RIGHT, padx=3)

        registrar_atajos_navegacion(ventana, master)

    return header
