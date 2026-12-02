from ...conexion import conectar
from ...Servicios.contexto_sucursal import obtener_sucursal
from ...Servicios.logger import obtener_logger

logger = obtener_logger("farmacia.facturas")


class dbFacturas:

    def __init__(self):
        self.sucursal = obtener_sucursal()

    def _sucursal_id(self):
        self.sucursal = obtener_sucursal()
        return self.sucursal.get("id", 0)

    def obtener_facturas(self, tipo_filtro="Todas"):
        con = None
        try:
            con = conectar()
            if con is None:
                return []
            cursor = con.cursor(dictionary=True)
            suc_id = self._sucursal_id()

            sql = """
                SELECT
                    f.id,
                    f.tipo,
                    f.id_referencia,
                    f.fecha,
                    s.direccion AS sucursal
                FROM facturas f
                LEFT JOIN sucursales s ON f.sucursal_id = s.id
                WHERE f.sucursal_id = %s
            """
            params = [suc_id]

            if tipo_filtro in ("Venta", "Compra"):
                sql += " AND f.tipo = %s"
                params.append(tipo_filtro)

            sql += " ORDER BY f.fecha DESC, f.id DESC"
            cursor.execute(sql, tuple(params))
            return cursor.fetchall()
        except Exception as e:
            logger.error("Error obtener_facturas: %s", e)
            return []
        finally:
            if con:
                con.close()

    def obtener_detalle_referencia(self, tipo, id_referencia):
        con = None
        try:
            con = conectar()
            if con is None:
                return []
            cursor = con.cursor(dictionary=True)
            suc_id = self._sucursal_id()

            if str(tipo).lower() == "venta":
                cursor.execute(
                    """
                    SELECT
                        p.nombre AS producto,
                        COALESCE(p.tipo, 'Medicamento') AS categoria,
                        c.nombre AS tercero,
                        v.cantidad,
                        v.total AS subtotal
                    FROM ventas v
                    LEFT JOIN productos p ON v.id_producto = p.id
                    LEFT JOIN clientes c ON v.id_cliente = c.id
                    WHERE v.id = %s AND v.sucursal_id = %s
                    """,
                    (id_referencia, suc_id),
                )
            else:
                cursor.execute(
                    """
                    SELECT
                        p.id AS id_producto,
                        p.nombre AS producto,
                        pr.nombre AS tercero,
                        co.cantidad,
                        co.precio_compra,
                        (co.cantidad * co.precio_compra) AS subtotal
                    FROM compras co
                    LEFT JOIN productos p ON co.id_producto = p.id
                    LEFT JOIN proveedores pr ON co.id_proveedor = pr.id
                    WHERE co.id = %s AND co.sucursal_id = %s
                    """,
                    (id_referencia, suc_id),
                )
            return cursor.fetchall()
        except Exception as e:
            logger.error("Error obtener_detalle_referencia: %s", e)
            return []
        finally:
            if con:
                con.close()

    def obtener_datos_reimpresion(self, tipo, id_referencia):
        """
        Recupera los datos completos desde MySQL para regenerar el PDF CFDI 4.0 de un folio
        (ideal cuando el comprobante fue generado en otra computadora conectada por Pinggy).
        """
        con = None
        try:
            con = conectar()
            if con is None:
                return None
            cursor = con.cursor(dictionary=True)
            suc = obtener_sucursal()
            suc_id = suc.get("id", 0)

            if str(tipo).lower() == "venta":
                cursor.execute(
                    """
                    SELECT
                        v.id_cliente,
                        p.nombre AS producto,
                        COALESCE(p.tipo, 'Medicamento') AS categoria,
                        v.cantidad,
                        v.total AS subtotal
                    FROM ventas v
                    LEFT JOIN productos p ON v.id_producto = p.id
                    WHERE v.id = %s AND v.sucursal_id = %s
                    """,
                    (id_referencia, suc_id),
                )
                filas = cursor.fetchall()
                if not filas:
                    return None

                id_cliente = filas[0]["id_cliente"]
                cursor.execute("SELECT * FROM clientes WHERE id = %s", (id_cliente,))
                cliente = cursor.fetchone() or {"nombre": "Público en General", "rfc": "XAXX010101000"}

                productos = [
                    (f["producto"] or "Producto", int(f["cantidad"] or 1), float(f["subtotal"] or 0), f["categoria"])
                    for f in filas
                ]
                total = round(sum(p[2] for p in productos), 2)
                return {
                    "tipo": "Venta",
                    "folio": int(id_referencia),
                    "cliente": cliente,
                    "productos": productos,
                    "total": total,
                    "descuento": 0.0,
                    "sucursal": suc,
                }
            else:
                detalles = self.obtener_detalle_referencia("Compra", id_referencia)
                if not detalles:
                    return None
                lineas = []
                total = 0.0
                for d in detalles:
                    sub = round(float(d.get("subtotal") or 0), 2)
                    total = round(total + sub, 2)
                    lineas.append(
                        f"Producto: {d.get('id_producto', '')} - {d.get('producto') or 'N/A'} "
                        f"| Proveedor: {d.get('tercero') or 'N/A'} "
                        f"| Cantidad: {d.get('cantidad', 0)} "
                        f"| Precio U.: ${float(d.get('precio_compra') or 0):.2f} | Subtotal: ${sub:.2f}"
                    )
                return {
                    "tipo": "Compra",
                    "folio": int(id_referencia),
                    "productos": lineas,
                    "total": total,
                    "sucursal": suc,
                }
        except Exception as e:
            logger.error("Error obtener_datos_reimpresion (%s #%s): %s", tipo, id_referencia, e)
            return None
        finally:
            if con:
                con.close()
