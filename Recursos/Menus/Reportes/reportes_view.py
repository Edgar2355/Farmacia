import csv
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from .dbReportes import dbReportes
from ... import estilo


class ReportesView(tk.Toplevel):

    def __init__(self, master=None):
        super().__init__(master)
        self.title("Centro de Reportes, Corte de Caja y Estadísticas - Farmacia CUCEI")
        estilo.centrar_ventana(self, 980, 620)
        self.configure(bg=estilo.backgroundColor)
        estilo.aplicar_tema(self)

        self.db = dbReportes()
        self.reporte_actual = "Sin seleccionar"
        self.encabezados_actuales = []

        estilo.crear_encabezado(
            self,
            "CENTRO DE REPORTES Y CORTE DE CAJA",
            "Esc para salir | Exportación directa a CSV compatible con Excel",
        )

        # =========================
        # BARRA DE FILTRO POR FECHAS
        # =========================
        filtro_bar = tk.Frame(self, bg=estilo.surfaceColor, bd=1, relief="solid", padx=14, pady=8)
        filtro_bar.pack(fill=tk.X, padx=18, pady=(12, 6))

        tk.Label(filtro_bar, text="Rango de Fechas (YYYY-MM-DD):", bg=estilo.surfaceColor, fg=estilo.textColor, font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=(0, 8))

        tk.Label(filtro_bar, text="Desde:", bg=estilo.surfaceColor, fg=estilo.mutedTextColor, font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.txt_fecha_ini = ttk.Entry(filtro_bar, width=13)
        self.txt_fecha_ini.pack(side=tk.LEFT, padx=(4, 12))

        tk.Label(filtro_bar, text="Hasta:", bg=estilo.surfaceColor, fg=estilo.mutedTextColor, font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.txt_fecha_fin = ttk.Entry(filtro_bar, width=13)
        self.txt_fecha_fin.pack(side=tk.LEFT, padx=(4, 12))

        ttk.Button(filtro_bar, text="Solo Hoy", style="BotonesEstilo.TButton", command=self.filtrar_hoy).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(filtro_bar, text="Todo el Historial", style="BotonesEstilo.TButton", command=self.limpiar_fechas).pack(side=tk.LEFT)

        self.lbl_resumen_caja = tk.Label(
            filtro_bar,
            text="",
            bg="#dcfce7",
            fg="#166534",
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=3,
        )
        self.lbl_resumen_caja.pack(side=tk.RIGHT)

        # =========================
        # BARRA DE SELECTORES DE REPORTE
        # =========================
        bar_btns = tk.Frame(self, bg=estilo.surfaceColor, bd=1, relief="solid", padx=12, pady=10)
        bar_btns.pack(fill=tk.X, padx=18, pady=(0, 8))

        for col_idx in range(4):
            bar_btns.columnconfigure(col_idx, weight=1)

        ttk.Button(
            bar_btns,
            text="Corte de Caja (Balance)",
            style="BotonesAceptar.TButton",
            command=self.reporte_corte_caja,
        ).grid(row=0, column=0, padx=5, pady=4, sticky="ew")

        ttk.Button(
            bar_btns,
            text="Ventas por Fecha",
            style="BotonesEstilo.TButton",
            command=self.reporte_ventas,
        ).grid(row=0, column=1, padx=5, pady=4, sticky="ew")

        ttk.Button(
            bar_btns,
            text="Compras por Fecha",
            style="BotonesEstilo.TButton",
            command=self.reporte_compras,
        ).grid(row=0, column=2, padx=5, pady=4, sticky="ew")

        ttk.Button(
            bar_btns,
            text="Mayores Ventas (Folios)",
            style="BotonesEstilo.TButton",
            command=self.reporte_facturas,
        ).grid(row=0, column=3, padx=5, pady=4, sticky="ew")

        ttk.Button(
            bar_btns,
            text="Productos Más Vendidos",
            style="BotonesEstilo.TButton",
            command=self.reporte_mas_vendidos,
        ).grid(row=1, column=0, padx=5, pady=4, sticky="ew")

        ttk.Button(
            bar_btns,
            text="Alerta Stock Crítico",
            style="BotonesEstilo.TButton",
            command=self.reporte_stock_critico,
        ).grid(row=1, column=1, padx=5, pady=4, sticky="ew")

        ttk.Button(
            bar_btns,
            text="Clientes por Ciudad",
            style="BotonesEstilo.TButton",
            command=self.reporte_clientes,
        ).grid(row=1, column=2, padx=5, pady=4, sticky="ew")

        ttk.Button(
            bar_btns,
            text="Exportar Reporte a CSV",
            style="BotonesAceptar.TButton",
            command=self.exportar_csv,
        ).grid(row=1, column=3, padx=5, pady=4, sticky="ew")

        # =========================
        # TITULO DEL REPORTE ACTIVO
        # =========================
        self.lbl_titulo = tk.Label(
            self,
            text="Mostrando: Corte de Caja",
            bg=estilo.backgroundColor,
            fg=estilo.headerColor,
            font=("Segoe UI", 12, "bold"),
            anchor="w",
        )
        self.lbl_titulo.pack(fill=tk.X, padx=18, pady=(2, 4))

        # =========================
        # TABLA CON SCROLLBAR
        # =========================
        frame_tabla = tk.Frame(self, bg=estilo.surfaceColor, bd=1, relief="solid")
        frame_tabla.pack(fill="both", expand=True, padx=18, pady=(0, 14))

        scroll_y = ttk.Scrollbar(frame_tabla, orient=tk.VERTICAL)
        self.tabla = ttk.Treeview(frame_tabla, show="headings", yscrollcommand=scroll_y.set)
        scroll_y.config(command=self.tabla.yview)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.tabla.pack(side=tk.LEFT, fill="both", expand=True)
        self.tabla.tag_configure("critico", background=estilo.DangerRowBg, foreground=estilo.DangerRowFg)
        self.tabla.tag_configure("total_row", background="#dbeafe", foreground="#1e3a8a", font=("Segoe UI", 10, "bold"))

        self.reporte_corte_caja()

        estilo.registrar_atajos_modulo(
            self,
            on_guardar=self.exportar_csv,
            on_limpiar=self.limpiar_fechas,
            widget_busqueda=self.txt_fecha_ini,
            extra={
                "<Control-e>": self.exportar_csv,
                "<Control-E>": self.exportar_csv,
            },
        )

    def _fechas_filtro(self):
        ini = self.txt_fecha_ini.get().strip() or None
        fin = self.txt_fecha_fin.get().strip() or None
        for val, nombre in ((ini, "Desde"), (fin, "Hasta")):
            if val:
                try:
                    datetime.strptime(val, "%Y-%m-%d")
                except ValueError:
                    messagebox.showwarning(
                        "Fecha inválida",
                        f"El campo '{nombre}' debe tener el formato YYYY-MM-DD (ej. 2026-12-01).",
                        parent=self,
                    )
                    return None, None
        return ini, fin

    def filtrar_hoy(self):
        hoy = datetime.now().strftime("%Y-%m-%d")
        self.txt_fecha_ini.delete(0, tk.END)
        self.txt_fecha_ini.insert(0, hoy)
        self.txt_fecha_fin.delete(0, tk.END)
        self.txt_fecha_fin.insert(0, hoy)
        self.reporte_corte_caja()

    def limpiar_fechas(self):
        self.txt_fecha_ini.delete(0, tk.END)
        self.txt_fecha_fin.delete(0, tk.END)
        self.reporte_corte_caja()

    def _configurar_columnas(self, titulo, definicion_columnas):
        self.reporte_actual = titulo
        self.lbl_titulo.config(text=f"Reporte Activo: {titulo}")
        self.lbl_resumen_caja.config(text="")
        self.tabla.delete(*self.tabla.get_children())

        ids_cols = [c[0] for c in definicion_columnas]
        self.encabezados_actuales = [c[1] for c in definicion_columnas]
        self.tabla["columns"] = ids_cols

        for col_id, texto, ancho, alineacion in definicion_columnas:
            self.tabla.heading(col_id, text=texto)
            self.tabla.column(col_id, width=ancho, anchor=alineacion)

    def reporte_corte_caja(self):
        ini, fin = self._fechas_filtro()
        self._configurar_columnas(
            "Corte de Caja (Balance Diario)",
            [
                ("fecha", "Fecha", 140, tk.CENTER),
                ("tickets", "Tickets Venta", 120, tk.CENTER),
                ("unidades", "Unidades Vend.", 130, tk.CENTER),
                ("ingresos", "Ingresos Ventas", 160, tk.CENTER),
                ("egresos", "Egresos Compras", 160, tk.CENTER),
                ("balance", "Balance Neto", 160, tk.CENTER),
            ],
        )
        datos = self.db.corte_de_caja(ini, fin)
        tot_tickets = tot_unid = 0
        tot_ing = tot_egr = 0.0
        for d in datos:
            tot_tickets += d["tickets"]
            tot_unid += d["unidades"]
            tot_ing += d["ingresos"]
            tot_egr += d["egresos"]
            self.tabla.insert(
                "",
                "end",
                values=(
                    d["fecha"],
                    d["tickets"],
                    d["unidades"],
                    f"${d['ingresos']:,.2f}",
                    f"${d['egresos']:,.2f}",
                    f"${d['balance']:,.2f}",
                ),
            )
        balance_total = round(tot_ing - tot_egr, 2)
        if datos:
            self.tabla.insert(
                "",
                "end",
                values=(
                    "TOTAL PERIODO",
                    tot_tickets,
                    tot_unid,
                    f"${tot_ing:,.2f}",
                    f"${tot_egr:,.2f}",
                    f"${balance_total:,.2f}",
                ),
                tags=("total_row",),
            )
        self.lbl_resumen_caja.config(
            text=f"Ingresos: ${tot_ing:,.2f}  |  Egresos: ${tot_egr:,.2f}  |  Balance: ${balance_total:,.2f}"
        )

    def reporte_clientes(self):
        self._configurar_columnas(
            "Clientes por Ciudad",
            [
                ("ciudad", "Ciudad", 350, tk.W),
                ("total", "Total de Clientes", 180, tk.CENTER),
            ],
        )
        for d in self.db.clientes_por_ciudad():
            self.tabla.insert("", "end", values=(d["ciudad"], d["total"]))

    def reporte_ventas(self):
        ini, fin = self._fechas_filtro()
        self._configurar_columnas(
            "Ventas por Fecha (Sucursal Actual)",
            [
                ("fecha", "Fecha", 240, tk.CENTER),
                ("num_ventas", "N° de Tickets", 160, tk.CENTER),
                ("total", "Total Ingresos", 220, tk.CENTER),
            ],
        )
        for d in self.db.ventas_por_fecha(ini, fin):
            self.tabla.insert(
                "",
                "end",
                values=(str(d["fecha"]), d.get("num_ventas", 0), f"${float(d['total'] or 0):,.2f}"),
            )

    def reporte_compras(self):
        ini, fin = self._fechas_filtro()
        self._configurar_columnas(
            "Compras por Fecha (Sucursal Actual)",
            [
                ("fecha", "Fecha", 240, tk.CENTER),
                ("num_compras", "N° de Órdenes", 160, tk.CENTER),
                ("total", "Total Compras", 220, tk.CENTER),
            ],
        )
        for d in self.db.compras_por_fecha(ini, fin):
            self.tabla.insert(
                "",
                "end",
                values=(str(d["fecha"]), d.get("num_compras", 0), f"${float(d['total'] or 0):,.2f}"),
            )

    def reporte_facturas(self):
        self._configurar_columnas(
            "Facturas con Mayores Ventas",
            [
                ("id", "Folio Venta", 100, tk.CENTER),
                ("cliente", "Cliente", 280, tk.W),
                ("articulos", "Unidades", 120, tk.CENTER),
                ("total", "Total Venta", 160, tk.CENTER),
                ("fecha", "Fecha", 200, tk.CENTER),
            ],
        )
        for d in self.db.facturas_mayores_ventas():
            self.tabla.insert(
                "",
                "end",
                values=(
                    d["id"],
                    d["cliente"],
                    d.get("articulos", 0),
                    f"${float(d['total'] or 0):,.2f}",
                    str(d["fecha"]),
                ),
            )

    def reporte_mas_vendidos(self):
        self._configurar_columnas(
            "Productos Más Vendidos",
            [
                ("id", "ID Producto", 100, tk.CENTER),
                ("nombre", "Producto", 280, tk.W),
                ("tipo", "Categoría", 150, tk.CENTER),
                ("unidades", "Unidades Vendidas", 150, tk.CENTER),
                ("ingresos", "Ingresos Generados", 180, tk.CENTER),
            ],
        )
        for d in self.db.productos_mas_vendidos():
            self.tabla.insert(
                "",
                "end",
                values=(
                    d["id"],
                    d["nombre"],
                    d["tipo"],
                    d["unidades_vendidas"],
                    f"${float(d['ingresos'] or 0):,.2f}",
                ),
            )

    def reporte_stock_critico(self):
        self._configurar_columnas(
            "Productos con Stock Crítico (<= 5 unidades)",
            [
                ("id", "ID", 80, tk.CENTER),
                ("nombre", "Producto", 260, tk.W),
                ("tipo", "Categoría", 150, tk.CENTER),
                ("stock", "Stock Actual", 130, tk.CENTER),
                ("proveedor", "Proveedor", 220, tk.W),
            ],
        )
        for d in self.db.stock_critico():
            self.tabla.insert(
                "",
                "end",
                values=(d["id"], d["nombre"], d["tipo"], d["stock"], d["proveedor"]),
                tags=("critico",),
            )

    def exportar_csv(self):
        filas = self.tabla.get_children()
        if not filas:
            messagebox.showwarning("Sin datos", "El reporte actual no contiene filas para exportar.", parent=self)
            return

        ruta_archivo = filedialog.asksaveasfilename(
            parent=self,
            title="Guardar Reporte como CSV",
            defaultextension=".csv",
            filetypes=[("Archivo CSV", "*.csv")],
            initialfile=f"reporte_{self.reporte_actual.lower().replace(' ', '_')}.csv",
        )
        if not ruta_archivo:
            return

        try:
            with open(ruta_archivo, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(self.encabezados_actuales)
                for item in filas:
                    writer.writerow(self.tabla.item(item, "values"))
            messagebox.showinfo("Exportación exitosa", f"Reporte guardado en:\n{ruta_archivo}", parent=self)
        except Exception as e:
            messagebox.showerror("Error al exportar", str(e), parent=self)
