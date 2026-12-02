from ...conexion import conectar
from ...Servicios.contexto_sucursal import obtener_sucursal
from ...Servicios.logger import obtener_logger

logger = obtener_logger("farmacia.reportes")


class dbReportes:

    def __init__(self):
        self.sucursal = obtener_sucursal()

    def _sucursal_id(self):
        self.sucursal = obtener_sucursal()
        return self.sucursal.get("id", 0)

    def clientes_por_ciudad(self):
        con = None
        try:
            con = conectar()
            cursor = con.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT
                    COALESCE(NULLIF(TRIM(ciudad), ''), 'No especificada') AS ciudad,
                    COUNT(*) AS total
                FROM clientes
                GROUP BY COALESCE(NULLIF(TRIM(ciudad), ''), 'No especificada')
                ORDER BY total DESC
                """
            )
            return cursor.fetchall()
        except Exception as e:
            logger.error("Error clientes_por_ciudad: %s", e)
            return []
        finally:
            if con:
                con.close()

    def ventas_por_fecha(self, fecha_inicio=None, fecha_fin=None):
        con = None
        try:
            con = conectar()
            cursor = con.cursor(dictionary=True)
            sql = """
                SELECT
                    DATE(fecha) AS fecha,
                    COUNT(DISTINCT id) AS num_ventas,
                    SUM(total) AS total
                FROM ventas
                WHERE sucursal_id = %s
            """
            params = [self._sucursal_id()]
            if fecha_inicio:
                sql += " AND DATE(fecha) >= %s"
                params.append(fecha_inicio)
            if fecha_fin:
                sql += " AND DATE(fecha) <= %s"
                params.append(fecha_fin)
            sql += " GROUP BY DATE(fecha) ORDER BY fecha DESC"
            cursor.execute(sql, tuple(params))
            return cursor.fetchall()
        except Exception as e:
            logger.error("Error ventas_por_fecha: %s", e)
            return []
        finally:
            if con:
                con.close()

    def compras_por_fecha(self, fecha_inicio=None, fecha_fin=None):
        con = None
        try:
            con = conectar()
            cursor = con.cursor(dictionary=True)
            sql = """
                SELECT
                    DATE(fecha) AS fecha,
                    COUNT(DISTINCT id) AS num_compras,
                    SUM(precio_compra * cantidad) AS total
                FROM compras
                WHERE sucursal_id = %s
            """
            params = [self._sucursal_id()]
            if fecha_inicio:
                sql += " AND DATE(fecha) >= %s"
                params.append(fecha_inicio)
            if fecha_fin:
                sql += " AND DATE(fecha) <= %s"
                params.append(fecha_fin)
            sql += " GROUP BY DATE(fecha) ORDER BY fecha DESC"
            cursor.execute(sql, tuple(params))
            return cursor.fetchall()
        except Exception as e:
            logger.error("Error compras_por_fecha: %s", e)
            return []
        finally:
            if con:
                con.close()

    def corte_de_caja(self, fecha_inicio=None, fecha_fin=None):
        """
        Genera el Corte de Caja (resumen diario de ingresos por ventas, egresos por compras,
        tickets, unidades vendidas y balance neto) para la sucursal activa.
        """
        con = None
        try:
            con = conectar()
            cursor = con.cursor(dictionary=True)
            suc_id = self._sucursal_id()

            sql_v = """
                SELECT
                    DATE(v.fecha) AS fecha,
                    COUNT(DISTINCT v.id) AS tickets,
                    COALESCE(SUM(v.cantidad), 0) AS unidades,
                    COALESCE(SUM(v.total), 0) AS ingresos
                FROM ventas v
                WHERE v.sucursal_id = %s
            """
            params_v = [suc_id]
            if fecha_inicio:
                sql_v += " AND DATE(v.fecha) >= %s"
                params_v.append(fecha_inicio)
            if fecha_fin:
                sql_v += " AND DATE(v.fecha) <= %s"
                params_v.append(fecha_fin)
            sql_v += " GROUP BY DATE(v.fecha)"
            cursor.execute(sql_v, tuple(params_v))
            ventas_dia = {str(r["fecha"]): r for r in cursor.fetchall()}

            sql_c = """
                SELECT
                    DATE(c.fecha) AS fecha,
                    COUNT(DISTINCT c.id) AS ordenes_compra,
                    COALESCE(SUM(c.precio_compra * c.cantidad), 0) AS egresos
                FROM compras c
                WHERE c.sucursal_id = %s
            """
            params_c = [suc_id]
            if fecha_inicio:
                sql_c += " AND DATE(c.fecha) >= %s"
                params_c.append(fecha_inicio)
            if fecha_fin:
                sql_c += " AND DATE(c.fecha) <= %s"
                params_c.append(fecha_fin)
            sql_c += " GROUP BY DATE(c.fecha)"
            cursor.execute(sql_c, tuple(params_c))
            compras_dia = {str(r["fecha"]): r for r in cursor.fetchall()}

            fechas = sorted(set(ventas_dia.keys()) | set(compras_dia.keys()), reverse=True)
            resultado = []
            for f in fechas:
                v = ventas_dia.get(f, {})
                c = compras_dia.get(f, {})
                ingresos = round(float(v.get("ingresos") or 0.0), 2)
                egresos = round(float(c.get("egresos") or 0.0), 2)
                resultado.append(
                    {
                        "fecha": f,
                        "tickets": int(v.get("tickets") or 0),
                        "unidades": int(v.get("unidades") or 0),
                        "ingresos": ingresos,
                        "egresos": egresos,
                        "balance": round(ingresos - egresos, 2),
                    }
                )
            return resultado
        except Exception as e:
            logger.error("Error corte_de_caja: %s", e)
            return []
        finally:
            if con:
                con.close()

    def facturas_mayores_ventas(self):
        con = None
        try:
            con = conectar()
            cursor = con.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT
                    v.id,
                    COALESCE(c.nombre, CONCAT('Cliente #', v.id_cliente)) AS cliente,
                    SUM(v.cantidad) AS articulos,
                    SUM(v.total) AS total,
                    MAX(v.fecha) AS fecha
                FROM ventas v
                LEFT JOIN clientes c ON v.id_cliente = c.id
                WHERE v.sucursal_id = %s
                GROUP BY v.id, v.id_cliente, c.nombre
                ORDER BY total DESC
                LIMIT 15
                """,
                (self._sucursal_id(),),
            )
            return cursor.fetchall()
        except Exception as e:
            logger.error("Error facturas_mayores_ventas: %s", e)
            return []
        finally:
            if con:
                con.close()

    def productos_mas_vendidos(self):
        con = None
        try:
            con = conectar()
            cursor = con.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT
                    p.id,
                    p.nombre,
                    p.tipo,
                    COALESCE(SUM(v.cantidad), 0) AS unidades_vendidas,
                    COALESCE(SUM(v.total), 0) AS ingresos
                FROM productos p
                INNER JOIN ventas v ON p.id = v.id_producto AND v.sucursal_id = p.sucursal_id
                WHERE p.sucursal_id = %s
                GROUP BY p.id, p.nombre, p.tipo
                ORDER BY unidades_vendidas DESC, ingresos DESC
                LIMIT 20
                """,
                (self._sucursal_id(),),
            )
            return cursor.fetchall()
        except Exception as e:
            logger.error("Error productos_mas_vendidos: %s", e)
            return []
        finally:
            if con:
                con.close()

    def stock_critico(self, umbral=5):
        con = None
        try:
            con = conectar()
            cursor = con.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT
                    p.id,
                    p.nombre,
                    p.tipo,
                    p.stock,
                    COALESCE(pr.nombre, 'Sin proveedor') AS proveedor
                FROM productos p
                LEFT JOIN proveedores pr ON p.id_proveedor = pr.id
                WHERE p.sucursal_id = %s AND p.stock <= %s
                ORDER BY p.stock ASC
                """,
                (self._sucursal_id(), umbral),
            )
            return cursor.fetchall()
        except Exception as e:
            logger.error("Error stock_critico: %s", e)
            return []
        finally:
            if con:
                con.close()
