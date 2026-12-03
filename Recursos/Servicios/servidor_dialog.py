"""Diálogo modal reutilizable para configurar la conexión MySQL (Localhost o Túnel Pinggy.io)."""
import tkinter as tk
from tkinter import ttk, messagebox

from .. import estilo
from ..conexion import (
    conectar,
    obtener_config_db,
    guardar_config_db,
    parsear_url_tunel,
    asegurar_base_datos,
)


def texto_estado_servidor_db():
    """Devuelve una cadena descriptiva del servidor MySQL activo (Local o Túnel Pinggy)."""
    cfg = obtener_config_db()
    modo = "Local" if cfg["host"] in ("localhost", "127.0.0.1") else "Túnel Pinggy"
    return f"BD ({modo}): {cfg['host']}:{cfg['port']}"


def abrir_dialogo_config_servidor(parent_window, on_success_callback=None):
    """
    Abre un cuadro de diálogo modal reutilizable (tanto desde Login como desde el Menú Principal)
    para conectar o cambiar en caliente entre un túnel Pinggy.io y Localhost (3306).
    """
    dlg = tk.Toplevel(parent_window)
    dlg.title("Configurar Conexión MySQL / Túnel Pinggy.io")
    estilo.centrar_ventana(dlg, 540, 430, maximizar=False)
    dlg.configure(bg=estilo.backgroundColor)
    dlg.transient(parent_window)
    dlg.grab_set()

    estilo.crear_encabezado(dlg, "Conexión a Base de Datos", "Cambiar entre Local y Pinggy.io")

    card = tk.Frame(dlg, bg=estilo.surfaceColor, bd=1, relief="solid", padx=20, pady=16)
    card.pack(fill=tk.BOTH, expand=True, padx=16, pady=14)
    card.columnconfigure(1, weight=1)

    cfg = obtener_config_db()
    modo_actual = "Local (XAMPP)" if cfg["host"] in ("localhost", "127.0.0.1") else "Túnel Remoto (Pinggy.io)"

    lbl_actual = tk.Label(
        card,
        text=f"Conexión actual: {modo_actual}  ->  {cfg['host']}:{cfg['port']}",
        bg="#dbeafe",
        fg="#1e3a8a",
        font=("Segoe UI", 9, "bold"),
        padx=8,
        pady=4,
        anchor="w",
    )
    lbl_actual.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))

    tk.Label(
        card,
        text="Enlace del Túnel Pinggy (pega la URL tcp://... que generó la consola):",
        bg=estilo.surfaceColor,
        fg=estilo.headerColor,
        font=("Segoe UI", 9, "bold"),
    ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 4))

    ent_url = ttk.Entry(card, width=54)
    ent_url.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 10))
    ent_url.insert(0, f"tcp://{cfg['host']}:{cfg['port']}")

    tk.Label(card, text="Usuario MySQL:", bg=estilo.surfaceColor, fg=estilo.textColor, font=("Segoe UI", 9, "bold")).grid(row=3, column=0, sticky="w", pady=4)
    ent_user = ttk.Entry(card, width=28)
    ent_user.grid(row=3, column=1, sticky="ew", padx=(8, 0), pady=4)
    ent_user.insert(0, cfg["user"])

    tk.Label(card, text="Contraseña MySQL:", bg=estilo.surfaceColor, fg=estilo.textColor, font=("Segoe UI", 9, "bold")).grid(row=4, column=0, sticky="w", pady=4)
    ent_pass = ttk.Entry(card, width=28, show="*")
    ent_pass.grid(row=4, column=1, sticky="ew", padx=(8, 0), pady=4)
    ent_pass.insert(0, cfg["password"])

    tk.Label(card, text="Base de Datos:", bg=estilo.surfaceColor, fg=estilo.textColor, font=("Segoe UI", 9, "bold")).grid(row=5, column=0, sticky="w", pady=4)
    ent_db = ttk.Entry(card, width=28)
    ent_db.grid(row=5, column=1, sticky="ew", padx=(8, 0), pady=4)
    ent_db.insert(0, cfg["database"])

    lbl_res = tk.Label(card, text="", bg=estilo.surfaceColor, fg=estilo.mutedTextColor, font=("Segoe UI", 9, "bold"))
    lbl_res.grid(row=6, column=0, columnspan=2, pady=(8, 6))

    def _guardar_y_probar(usar_local=False):
        if usar_local:
            host, port = "localhost", 3306
            ent_url.delete(0, tk.END)
            ent_url.insert(0, "tcp://localhost:3306")
        else:
            host, port = parsear_url_tunel(ent_url.get())
            if "xxxx" in host.lower() or "12345" == str(port):
                messagebox.showwarning(
                    "Enlace de ejemplo detectado",
                    "Pegaste un enlace de ejemplo.\n\n"
                    "Para obtener el enlace real:\n"
                    "1. Abre 'Compartir_BD_Pinggy.bat' (o .sh en Linux) en la PC que tiene MySQL.\n"
                    "2. Espera unos segundos a que la consola muestre la URL que empieza con 'tcp://'.\n"
                    "3. Copia esa URL real y pégala aquí.\n\n"
                    "Si quieres usar el MySQL de tu propia PC, haz clic en 'Usar Localhost (3306)'.",
                    parent=dlg,
                )
                return

        cfg_previa = obtener_config_db()
        lbl_res.config(text=f"Probando conexión a {host}:{port}...", fg=estilo.buttonColor)
        dlg.update_idletasks()

        guardar_config_db(
            host=host,
            port=port,
            user=ent_user.get(),
            password=ent_pass.get(),
            database=ent_db.get(),
        )

        try:
            if str(host).lower() in ("localhost", "127.0.0.1"):
                asegurar_base_datos(obtener_config_db())
            con = conectar(forzar_nueva=True)
            if con:
                con.close()
            if callable(on_success_callback):
                on_success_callback()
            messagebox.showinfo(
                "Conexión Actualizada",
                f"Conectado exitosamente al servidor MySQL en:\n{host}:{port}\n\n"
                "Las sucursales y módulos ahora operan sobre este servidor.",
                parent=dlg,
            )
            dlg.destroy()
        except Exception as e:
            guardar_config_db(
                host=cfg_previa["host"],
                port=cfg_previa["port"],
                user=cfg_previa["user"],
                password=cfg_previa["password"],
                database=cfg_previa["database"],
            )
            if callable(on_success_callback):
                on_success_callback()
            lbl_res.config(
                text="No se pudo conectar. Se mantuvo la conexión anterior.",
                fg=estilo.CancelButtonColor,
            )
            messagebox.showerror(
                "Error de Conexión",
                f"No se pudo establecer conexión con {host}:{port}.\n"
                f"Se restauró tu configuración anterior ({cfg_previa['host']}:{cfg_previa['port']}).\n\n"
                f"Detalle técnico: {e}",
                parent=dlg,
            )

    btns = tk.Frame(card, bg=estilo.surfaceColor)
    btns.grid(row=7, column=0, columnspan=2, sticky="ew", pady=(4, 0))

    ttk.Button(
        btns,
        text="Conectar / Cambiar Túnel",
        style="BotonesAceptar.TButton",
        command=lambda: _guardar_y_probar(usar_local=False),
    ).pack(side=tk.LEFT, padx=(0, 8))

    ttk.Button(
        btns,
        text="Usar Localhost (3306)",
        style="BotonesEstilo.TButton",
        command=lambda: _guardar_y_probar(usar_local=True),
    ).pack(side=tk.LEFT)
