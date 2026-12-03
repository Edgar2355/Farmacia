from ...conexion import conectar
from ...Servicios.contexto_sucursal import obtener_sucursal
from ...Servicios.validaciones import calcular_descuento_y_puntos, es_cliente_publico_general
from ...Servicios.logger import obtener_logger
from .factura import generar_factura_venta
from ..Compras.email_service import enviar_factura

logger = obtener_logger("farmacia.ventas")


class dbVenta:

    def __init__(self):
        self.sucursal = obtener_sucursal()

    def _sucursal_actual(self):
        self.sucursal = obtener_sucursal()
        return self.sucursal

    def obtener_maxID(self):
        con = None
        try:
            con = conectar()
            cursor = con.cursor(dictionary=True)
            cursor.execute("SELECT MAX(id) AS maximo FROM ventas")
            row = cursor.fetchone()
            if row and row["maximo"] is not None:
                return int(row["maximo"])
            return 0
        except Exception as e:
            logger.error("Error obtener_maxID ventas: %s", e)
            return 0
        finally:
            if con:
                con.close()

    def obtener_clientes(self):
        con = None
        try:
            con = conectar()
            cursor = con.cursor(dictionary=True)
            cursor.execute("SELECT id, nombre, correo, rfc, ciudad, puntos FROM clientes ORDER BY nombre ASC")
            return cursor.fetchall()
        except Exception as e:
            logger.error("Error obtener_clientes: %s", e)
            return []
        finally:
            if con:
                con.close()

    def obtener_o_crear_publico_general(self):
        """Obtiene (o crea si no existe) el cliente 'Público en General' para ventas rápidas sin RFC."""
        con = None
        try:
            con = conectar()
            cursor = con.cursor(dictionary=True)
            cursor.execute(
                "SELECT id, nombre, correo, rfc, ciudad, puntos FROM clientes WHERE nombre = %s LIMIT 1",
                ("Público en General",),
            )
            existente = cursor.fetchone()
            if existente:
                return existente

            cursor.execute(
                """
                INSERT INTO clientes (nombre, telefono, correo, rfc, ciudad, puntos)
                VALUES (%s, %s, %s, %s, %s, 0)
                """,
                ("Público en General", "0000000000", "", "XAXX010101000", "Guadalajara"),
            )
            con.commit()
            return {
                "id": cursor.lastrowid,
                "nombre": "Público en General",
                "correo": "",
                "rfc": "XAXX010101000",
                "ciudad": "Guadalajara",
                "puntos": 0,
            }
        except Exception as e:
            if con:
                con.rollback()
            logger.error("Error obtener_o_crear_publico_general: %s", e)
            return None
        finally:
            if con:
                con.close()

    def obtener_productos(self):
        con = None
        try:
            con = conectar()
            suc = self._sucursal_actual()
            cursor = con.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT id, nombre, tipo, precio_venta, stock, receta
                FROM productos
                WHERE sucursal_id = %s
                ORDER BY nombre ASC
                """,
                (suc["id"],),
            )
            return cursor.fetchall()
        except Exception as e:
            logger.error("Error obtener_productos ventas: %s", e)
            return []
        finally:
            if con:
                con.close()

    def obtener_productoID(self, nombre):
        con = None
        try:
            con = conectar()
            suc = self._sucursal_actual()
            cursor = con.cursor(dictionary=True)
            cursor.execute(
                "SELECT id FROM productos WHERE nombre = %s AND sucursal_id = %s",
                (nombre, suc["id"]),
            )
            datos = cursor.fetchone()
            return datos["id"] if datos else None
        finally:
            if con:
                con.close()

    def registrar(self, id_venta, id_cliente, productos_datos, total, forma_pago="01 - Efectivo"):
        """
        Registra una venta multi-producto dentro de una transacción ACID con bloqueo pesimista
        (SELECT ... FOR UPDATE). Si cualquier producto carece de stock, se revierte toda la venta.
        """
        if not productos_datos:
            return False, "No hay productos en el carrito."

        con = None
        try:
            con = conectar()
            suc = self._sucursal_actual()
            cursor = con.cursor(dictionary=True)

            # Obtener el folio real al momento de la transacción
            cursor.execute("SELECT COALESCE(MAX(id), 0) + 1 AS siguiente_id FROM ventas")
            folio_real = int(cursor.fetchone()["siguiente_id"])
            id_venta = max(int(id_venta), folio_real)

            cursor.execute("SELECT * FROM clientes WHERE id = %s FOR UPDATE", (id_cliente,))
            cliente = cursor.fetchone()
            if not cliente:
                con.rollback()
                return False, "Cliente no encontrado"

            es_pub_gen = es_cliente_publico_general(cliente)
            puntos_anteriores = int(cliente.get("puntos") or 0)
            descuento, nuevos_puntos, total_final = calcular_descuento_y_puntos(
                puntos_anteriores,
                total,
                es_publico_general=es_pub_gen,
            )
            puntos_ganados = max(0, nuevos_puntos - puntos_anteriores) if (descuento == 0 and not es_pub_gen) else 0

            factor_descuento = (total_final / float(total)) if float(total) > 0 else 1.0
            productos_para_factura = []

            for dato in productos_datos:
                nombre_producto = dato[0]
                cantidad = int(dato[1])
                subtotal = float(dato[2])

                # Bloqueo pesimista FOR UPDATE para evitar sobreventa concurrente por Pinggy
                cursor.execute(
                    "SELECT * FROM productos WHERE nombre = %s AND sucursal_id = %s FOR UPDATE",
                    (nombre_producto, suc["id"]),
                )
                producto = cursor.fetchone()
                if not producto:
                    con.rollback()
                    return False, f"Producto '{nombre_producto}' no encontrado en esta sucursal"

                producto_id = producto["id"]
                stock_actual = int(producto["stock"])

                if cantidad <= 0:
                    con.rollback()
                    return False, f"Cantidad inválida para {nombre_producto}"

                if cantidad > stock_actual:
                    con.rollback()
                    return False, f"Stock insuficiente para {nombre_producto} (Disponible: {stock_actual})"

                total_linea = round(subtotal * factor_descuento, 2)
                categoria_prod = producto.get("tipo") or "Medicamento"
                productos_para_factura.append((nombre_producto, cantidad, subtotal, categoria_prod))

                cursor.execute(
                    """
                    INSERT INTO ventas (id, id_cliente, id_producto, cantidad, total, fecha, sucursal_id)
                    VALUES (%s, %s, %s, %s, %s, NOW(), %s)
                    """,
                    (id_venta, id_cliente, producto_id, cantidad, total_linea, suc["id"]),
                )

                cursor.execute(
                    """
                    UPDATE productos
                    SET stock = stock - %s
                    WHERE id = %s AND sucursal_id = %s
                    """,
                    (cantidad, producto_id, suc["id"]),
                )

            cursor.execute(
                "UPDATE clientes SET puntos = %s WHERE id = %s",
                (nuevos_puntos, id_cliente),
            )

            cursor.execute(
                """
                INSERT INTO facturas (tipo, id_referencia, fecha, sucursal_id)
                VALUES ('Venta', %s, NOW(), %s)
                """,
                (id_venta, suc["id"]),
            )

            con.commit()
            logger.info(
                "Venta #%s registrada (Sucursal %s, Cliente %s, Total=$%.2f, Pago=%s).",
                id_venta,
                suc["id"],
                id_cliente,
                total_final,
                forma_pago,
            )

            archivo = generar_factura_venta(
                cliente,
                productos_para_factura,
                total,
                descuento,
                suc,
                folio=id_venta,
                forma_pago=forma_pago,
            )

            correo_cliente = (cliente.get("correo") or "").strip()
            if correo_cliente and "@" in correo_cliente:
                cuerpo_mail = (
                    f"Hola {cliente['nombre']},\n\n"
                    f"Adjuntamos la factura CFDI 4.0 de tu compra #{id_venta} en Farmacia CUCEI.\n"
                    f"Forma de Pago: {forma_pago}\n"
                    f"Subtotal: ${float(total):.2f}\n"
                    f"Descuento aplicado: ${descuento:.2f}\n"
                    f"Total pagado: ${total_final:.2f}\n"
                    f"Puntos acumulados actuales: {nuevos_puntos}\n\n"
                    f"¡Gracias por tu preferencia!"
                )
                enviar_factura(
                    correo_cliente,
                    f"Factura CFDI 4.0 #{id_venta} - Farmacia CUCEI",
                    cuerpo_mail,
                    archivo,
                    async_send=True,
                )

            if es_pub_gen:
                detalle_puntos = "Venta a Público en General (no acumula puntos)"
            elif descuento > 0:
                detalle_puntos = f"Puntos canjeados (10% desc.) | Saldo actual: {nuevos_puntos} pts"
            else:
                detalle_puntos = f"Puntos agregados: +{puntos_ganados} pts | Saldo actual: {nuevos_puntos} pts"
            msg_exito = (
                f"Venta #{id_venta} realizada correctamente.\n"
                f"Forma de pago: {forma_pago}\n"
                f"Subtotal: ${float(total):.2f}\n"
                f"Descuento por puntos: -${descuento:.2f}\n"
                f"Total pagado: ${total_final:.2f}\n"
                f"{detalle_puntos}\n"
                f"Factura PDF guardada en: {archivo}"
            )
            return True, msg_exito

        except Exception as e:
            if con:
                con.rollback()
            logger.exception("Error registrando venta #%s: %s", id_venta, e)
            return False, str(e)
        finally:
            if con:
                con.close()
