import unittest
import os
import warnings
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

from Recursos import version
from Recursos import conexion
from Recursos import estilo
from Recursos.Servicios.validaciones import (
    validar_entero_positivo,
    validar_flotante_positivo,
    validar_correo,
    validar_telefono,
    calcular_descuento_y_puntos,
    es_cliente_publico_general,
)
from Recursos.Servicios import contexto_sucursal
from Recursos.Servicios.logger import obtener_logger
from Recursos.Menus.Usuarios.dbUsuario import hash_password, dbUsuario
from Recursos.Menus.Sucursales.dbSucursal import dbSucursal
from Recursos.Menus.Productos.dbproducto import dbProducto
from Recursos.Menus.Proveedores.proveedor import Proveedor
from Recursos.Menus.Proveedores.dbproveedor import DBProveedor
from Recursos.Menus.Compras.dbCompra import dbCompra
from Recursos.Menus.Compras import email_service
from Recursos.Menus.Ventas.dbVenta import dbVenta
from Recursos.Menus.Ventas.factura import (
    generar_factura_venta,
    generar_factura_compra,
    calcular_desglose_fiscal_cfdi,
)
from Recursos.Menus.Reportes.dbReportes import dbReportes
from Recursos.Menus.Facturas.dbFacturas import dbFacturas


class TestValidaciones(unittest.TestCase):

    def test_validar_entero_positivo(self):
        ok, msg, val = validar_entero_positivo("15", "Cantidad")
        self.assertTrue(ok)
        self.assertEqual(val, 15)

        ok, msg, val = validar_entero_positivo("0", "Cantidad", permitir_cero=False)
        self.assertFalse(ok)

        ok, msg, val = validar_entero_positivo("0", "Stock", permitir_cero=True)
        self.assertTrue(ok)
        self.assertEqual(val, 0)

        ok, msg, val = validar_entero_positivo("-5", "Stock", permitir_cero=True)
        self.assertFalse(ok)

        ok, msg, val = validar_entero_positivo("abc", "Cantidad")
        self.assertFalse(ok)

    def test_validar_flotante_positivo(self):
        ok, msg, val = validar_flotante_positivo("45.556", "Precio")
        self.assertTrue(ok)
        self.assertEqual(val, 45.56)

        ok, msg, val = validar_flotante_positivo("-10.0", "Precio")
        self.assertFalse(ok)

        ok, msg, val = validar_flotante_positivo("", "Precio")
        self.assertFalse(ok)

    def test_validar_correo(self):
        self.assertTrue(validar_correo("cliente@cucei.udg.mx")[0])
        self.assertTrue(validar_correo("", obligatorio=False)[0])
        self.assertFalse(validar_correo("", obligatorio=True)[0])
        self.assertFalse(validar_correo("correo_invalido")[0])

    def test_validar_telefono(self):
        self.assertTrue(validar_telefono("3312345678")[0])
        self.assertTrue(validar_telefono("+52 (33) 1234-5678")[0])
        self.assertFalse(validar_telefono("123")[0])
        self.assertFalse(validar_telefono("abcdefg")[0])

    def test_calcular_descuento_y_puntos(self):
        # Con >= 50 puntos: 10% de descuento y puntos reiniciados a 0
        descuento, nuevos_puntos, total_final = calcular_descuento_y_puntos(50, 1000.0)
        self.assertEqual(descuento, 100.0)
        self.assertEqual(nuevos_puntos, 0)
        self.assertEqual(total_final, 900.0)

        # Por cada $100 de compra se agregan 2 puntos automáticamente
        descuento, nuevos_puntos, total_final = calcular_descuento_y_puntos(20, 600.0)
        self.assertEqual(descuento, 0.0)
        self.assertEqual(nuevos_puntos, 32)  # 20 + (6 * 2)
        self.assertEqual(total_final, 600.0)

        descuento, nuevos_puntos, total_final = calcular_descuento_y_puntos(10, 250.0)
        self.assertEqual(descuento, 0.0)
        self.assertEqual(nuevos_puntos, 14)  # 10 + (2 * 2)
        self.assertEqual(total_final, 250.0)

        descuento, nuevos_puntos, total_final = calcular_descuento_y_puntos(5, 100.0)
        self.assertEqual(descuento, 0.0)
        self.assertEqual(nuevos_puntos, 7)  # 5 + (1 * 2)
        self.assertEqual(total_final, 100.0)

        descuento, nuevos_puntos, total_final = calcular_descuento_y_puntos(5, 99.99)
        self.assertEqual(descuento, 0.0)
        self.assertEqual(nuevos_puntos, 5)  # menor a $100 -> +0 pts
        self.assertEqual(total_final, 99.99)

    def test_publico_general_no_acumula_ni_canjea_puntos(self):
        self.assertTrue(es_cliente_publico_general({"nombre": "Público en General", "rfc": "XAXX010101000"}))
        self.assertFalse(es_cliente_publico_general({"nombre": "Edgar", "rfc": "ESHE000101AB1"}))
        descuento, nuevos_puntos, total_final = calcular_descuento_y_puntos(
            60, 500.0, es_publico_general=True
        )
        self.assertEqual(descuento, 0.0)
        self.assertEqual(nuevos_puntos, 0)
        self.assertEqual(total_final, 500.0)


class TestContextoYConexion(unittest.TestCase):

    def test_version_v1_0_0(self):
        self.assertEqual(version.__version__, "1.0.0")
        logger = obtener_logger("farmacia.test")
        self.assertIsNotNone(logger)

    def test_registro_atajos_globales_y_modulo(self):
        self.assertGreaterEqual(len(estilo.CATALOGO_ATAJOS), 15)

        fake_win = MagicMock()
        fake_master = MagicMock()
        fake_master.obtener_rutas_navegacion.return_value = [
            ("Ventas", "VentaView", lambda: None),
            ("Clientes", "ClientesView", lambda: None),
            ("Productos", "ProductosView", lambda: None),
        ]
        estilo.registrar_atajos_navegacion(fake_win, fake_master)
        teclas = [c[0][0] for c in fake_win.bind.call_args_list]
        self.assertIn("<F1>", teclas)
        self.assertIn("<F2>", teclas)
        self.assertIn("<F3>", teclas)
        self.assertIn("<F12>", teclas)
        self.assertIn("<Control-p>", teclas)

        fake_mod = MagicMock()
        fake_entry = MagicMock()
        estilo.registrar_atajos_modulo(
            fake_mod,
            on_guardar=lambda: None,
            on_limpiar=lambda: None,
            widget_busqueda=fake_entry,
            extra={"<Control-i>": lambda: None},
        )
        teclas_mod = [c[0][0] for c in fake_mod.bind.call_args_list]
        self.assertIn("<Control-s>", teclas_mod)
        self.assertIn("<Control-Return>", teclas_mod)
        self.assertIn("<Control-l>", teclas_mod)
        self.assertIn("<Control-f>", teclas_mod)
        self.assertIn("<Control-i>", teclas_mod)

    def test_lectura_y_escritura_sucursal_json(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta_temp = Path(tmpdir) / "sucursal.json"
            with patch.object(contexto_sucursal, "ARCHIVO_SUCURSAL", ruta_temp):
                suc = contexto_sucursal.obtener_sucursal()
                self.assertIn("id", suc)
                self.assertIn("direccion", suc)

                contexto_sucursal.guardar_sucursal({"id": 12, "direccion": "Av. Revolución 1500"})
                leida = contexto_sucursal.obtener_sucursal()
                self.assertEqual(leida["id"], 12)
                self.assertEqual(leida["direccion"], "Av. Revolución 1500")

    def test_lectura_sucursal_json_codificacion_latin1(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta_temp = Path(tmpdir) / "sucursal.json"
            contenido_latin1 = '{\n    "id": 1,\n    "direccion": "Blvd. Marcelino García Barragán 1421"\n}'.encode("latin-1")
            ruta_temp.write_bytes(contenido_latin1)

            with patch.object(contexto_sucursal, "ARCHIVO_SUCURSAL", ruta_temp):
                leida = contexto_sucursal.obtener_sucursal()
                self.assertEqual(leida["id"], 1)
                self.assertIn("García", leida["direccion"])

    def test_parseo_url_tunel_pinggy(self):
        host, port = conexion.parsear_url_tunel("tcp://rnxyz-189-203.a.free.pinggy.link:43219")
        self.assertEqual(host, "rnxyz-189-203.a.free.pinggy.link")
        self.assertEqual(port, 43219)

        host2, port2 = conexion.parsear_url_tunel("localhost")
        self.assertEqual(host2, "localhost")
        self.assertEqual(port2, 3306)

    def test_conexion_persistente_wrapper_reutiliza_socket_y_hace_rollback_en_close(self):
        raw_mock = MagicMock()
        raw_mock.in_transaction = True
        wrapper = conexion.ConexionPersistenteWrapper(raw_mock)
        wrapper.close()
        raw_mock.rollback.assert_called_once()
        raw_mock.close.assert_not_called()
        wrapper.cerrar_definitivamente()
        raw_mock.close.assert_called_once()

    @patch("Recursos.conexion.obtener_config_db")
    @patch("mysql.connector.connect")
    def test_conectar_remoto_reintenta_ssl_tras_error_2013(self, mock_connect, mock_cfg):
        mock_cfg.return_value = {
            "host": "demo-abc.run.pinggy-free.link",
            "port": 45113,
            "user": "root",
            "password": "secret",
            "database": "dbfarmacia",
        }
        fake_raw = MagicMock()
        fake_raw.is_connected.return_value = True
        mock_connect.side_effect = [
            Exception("2013: Lost connection to MySQL server during query"),
            fake_raw,
        ]

        conexion.cerrar_pool_conexiones()
        try:
            con = conexion.conectar(forzar_nueva=True)
            self.assertIsNotNone(con)
            self.assertEqual(mock_connect.call_count, 2)
            primer_kwargs = mock_connect.call_args_list[0].kwargs
            segundo_kwargs = mock_connect.call_args_list[1].kwargs
            self.assertEqual(primer_kwargs["connection_timeout"], 20)
            self.assertFalse(primer_kwargs["ssl_disabled"])
            self.assertTrue(segundo_kwargs["ssl_disabled"])
        finally:
            conexion.cerrar_pool_conexiones()

    def test_asegurar_carpetas_proyecto_y_parser_plantilla_sql(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            carpetas_tmp = (
                base / "Facturas",
                base / "Facturas" / "Ventas",
                base / "Facturas" / "Compras",
                base / "logs",
            )
            with patch.object(conexion, "CARPETAS_REQUERIDAS", carpetas_tmp):
                creadas = conexion.asegurar_carpetas_proyecto()
                self.assertEqual(len(creadas), 4)
                for c in carpetas_tmp:
                    self.assertTrue(c.exists())
                # Segunda llamada es idempotente
                self.assertEqual(conexion.asegurar_carpetas_proyecto(), [])

        self.assertTrue(conexion.ARCHIVO_PLANTILLA_SQL.exists())
        sentencias = conexion._dividir_sentencias_sql(
            conexion.ARCHIVO_PLANTILLA_SQL.read_text(encoding="utf-8")
        )
        self.assertGreaterEqual(len(sentencias), 15)
        self.assertTrue(any("CREATE TABLE `sucursales`" in s for s in sentencias))
        self.assertTrue(any("CREATE TABLE `usuarios`" in s for s in sentencias))

    @patch("Recursos.conexion.obtener_config_db")
    @patch("Recursos.conexion.asegurar_base_datos")
    @patch("mysql.connector.connect")
    def test_conectar_crea_bd_automaticamente_ante_error_1049(self, mock_connect, mock_asegurar_bd, mock_cfg):
        mock_cfg.return_value = {
            "host": "localhost",
            "port": 3306,
            "user": "root",
            "password": "",
            "database": "dbfarmacia",
        }
        fake_raw = MagicMock()
        fake_raw.is_connected.return_value = True
        mock_connect.side_effect = [
            Exception("1049 (42000): Unknown database 'dbfarmacia'"),
            fake_raw,
        ]

        conexion.cerrar_pool_conexiones()
        try:
            con = conexion.conectar(forzar_nueva=True)
            self.assertIsNotNone(con)
            mock_asegurar_bd.assert_called_once()
            self.assertEqual(mock_connect.call_count, 2)
        finally:
            conexion.cerrar_pool_conexiones()


class TestDAOsTransaccionesYSeguridad(unittest.TestCase):

    def test_hash_password_longitud_compatible(self):
        h = hash_password("secreto123")
        self.assertEqual(len(h), 50)
        self.assertEqual(h, hash_password("secreto123"))

    @patch("Recursos.Menus.Usuarios.dbUsuario.conectar")
    def test_login_migra_contrasena_legacy_a_sha256(self, mock_conectar):
        mock_con = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = {
            "id": 1,
            "nombre": "prueba",
            "rol": "Administrador",
            "sucursal_id": 1,
            "password": "123",  # texto plano legacy
        }
        mock_con.cursor.return_value = mock_cursor
        mock_conectar.return_value = mock_con

        dao = dbUsuario()
        sesion = dao.login("prueba", "123", 1)
        self.assertIsNotNone(sesion)
        self.assertEqual(sesion["nombre"], "prueba")
        # Verificar que ejecutó el UPDATE para migrar a hash SHA-256 y confirmó con commit()
        llamadas_sql = [c[0][0] for c in mock_cursor.execute.call_args_list]
        self.assertTrue(any("UPDATE usuarios SET password=%s" in s for s in llamadas_sql))
        mock_con.commit.assert_called_once()

    @patch("Recursos.Menus.Sucursales.dbSucursal.conectar")
    def test_eliminar_sucursal_apunta_a_tabla_sucursales(self, mock_conectar):
        mock_con = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.rowcount = 1
        mock_con.cursor.return_value = mock_cursor
        mock_conectar.return_value = mock_con

        dao = dbSucursal()
        ok = dao.eliminar(3)

        self.assertTrue(ok)
        sql_ejecutado = mock_cursor.execute.call_args[0][0]
        self.assertIn("DELETE FROM sucursales", sql_ejecutado)
        self.assertNotIn("clientes", sql_ejecutado)

    @patch("Recursos.Menus.Productos.dbproducto.conectar")
    @patch("Recursos.Menus.Productos.dbproducto.obtener_sucursal")
    def test_insertar_producto_incluye_sucursal_id(self, mock_suc, mock_conectar):
        mock_suc.return_value = {"id": 7, "direccion": "Sucursal Norte"}
        mock_con = MagicMock()
        mock_cursor = MagicMock()
        mock_con.cursor.return_value = mock_cursor
        mock_conectar.return_value = mock_con

        dao = dbProducto()
        ok = dao.insertar("Paracetamol 500mg", "Medicamento", 1, 15.0, 28.0, 40, 0)
        self.assertTrue(ok)

        sql_ejecutado, params = mock_cursor.execute.call_args[0]
        self.assertIn("sucursal_id", sql_ejecutado)
        self.assertEqual(params[-1], 7)

    @patch("Recursos.Menus.Proveedores.dbproveedor.conectar")
    def test_insertar_proveedor_incluye_direccion(self, mock_conectar):
        mock_con = MagicMock()
        mock_cursor = MagicMock()
        mock_con.cursor.return_value = mock_cursor
        mock_conectar.return_value = mock_con

        dao = DBProveedor()
        prov = Proveedor(None, "Farmacéutica GDL", "contacto@fgdl.mx", "3311223344", "Calz. Independencia 200")
        ok = dao.insertar(prov)
        self.assertTrue(ok)

        sql_ejecutado, params = mock_cursor.execute.call_args[0]
        self.assertIn("direccion", sql_ejecutado)
        self.assertEqual(params[3], "Calz. Independencia 200")

    @patch("Recursos.Menus.Ventas.dbVenta.conectar")
    @patch("Recursos.Menus.Ventas.dbVenta.obtener_sucursal")
    def test_venta_rollback_atomico_si_falla_segundo_producto_sin_stock(self, mock_suc, mock_conectar):
        mock_suc.return_value = {"id": 1, "direccion": "Sucursal CUCEI"}
        mock_con = MagicMock()
        mock_cursor = MagicMock()
        # Secuencia: 1) MAX(id), 2) Cliente, 3) Producto 1 (stock ok=10), 4) Producto 2 (stock=1 < pedido=5)
        mock_cursor.fetchone.side_effect = [
            {"siguiente_id": 10},
            {"id": 1, "nombre": "Ana", "puntos": 0, "correo": ""},
            {"id": 101, "nombre": "Paracetamol", "tipo": "Medicamento", "stock": 10},
            {"id": 102, "nombre": "Shampoo", "tipo": "Higiene", "stock": 1},
        ]
        mock_con.cursor.return_value = mock_cursor
        mock_conectar.return_value = mock_con

        dao = dbVenta()
        ok, msg = dao.registrar(
            10,
            1,
            [("Paracetamol", 2, 50.0), ("Shampoo", 5, 250.0)],
            300.0,
        )
        self.assertFalse(ok)
        self.assertIn("Stock insuficiente", msg)
        mock_con.rollback.assert_called()
        mock_con.commit.assert_not_called()

    @patch("Recursos.Menus.Reportes.dbReportes.conectar")
    @patch("Recursos.Menus.Reportes.dbReportes.obtener_sucursal")
    def test_corte_de_caja_calcula_balance_neto(self, mock_suc, mock_conectar):
        mock_suc.return_value = {"id": 1, "direccion": "CUCEI"}
        mock_con = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchall.side_effect = [
            [{"fecha": "2026-12-01", "tickets": 4, "unidades": 9, "ingresos": 1250.0}],
            [{"fecha": "2026-12-01", "ordenes_compra": 1, "egresos": 450.0}],
        ]
        mock_con.cursor.return_value = mock_cursor
        mock_conectar.return_value = mock_con

        dao = dbReportes()
        res = dao.corte_de_caja("2026-12-01", "2026-12-01")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["ingresos"], 1250.0)
        self.assertEqual(res[0]["egresos"], 450.0)
        self.assertEqual(res[0]["balance"], 800.0)

    @patch("Recursos.Menus.Facturas.dbFacturas.conectar")
    @patch("Recursos.Menus.Facturas.dbFacturas.obtener_sucursal")
    def test_reimpresion_factura_venta_desde_bd(self, mock_suc, mock_conectar):
        mock_suc.return_value = {"id": 1, "direccion": "CUCEI 44430"}
        mock_con = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = [
            {"id_cliente": 5, "producto": "Ibuprofeno", "categoria": "Medicamento", "cantidad": 2, "subtotal": 80.0}
        ]
        mock_cursor.fetchone.return_value = {"id": 5, "nombre": "Carlos", "rfc": "CARC850101AB1", "ciudad": "GDL 44100"}
        mock_con.cursor.return_value = mock_cursor
        mock_conectar.return_value = mock_con

        dao = dbFacturas()
        datos = dao.obtener_datos_reimpresion("Venta", 42)
        self.assertIsNotNone(datos)
        self.assertEqual(datos["folio"], 42)
        self.assertEqual(datos["total"], 80.0)
        self.assertEqual(datos["productos"][0][3], "Medicamento")

    @patch("Recursos.Menus.Usuarios.dbUsuario.conectar")
    def test_no_permite_eliminar_ultimo_administrador(self, mock_conectar):
        mock_con = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.side_effect = [
            {"rol": "Administrador"},
            {"total": 1},
        ]
        mock_con.cursor.return_value = mock_cursor
        mock_conectar.return_value = mock_con

        dao = dbUsuario()
        ok = dao.eliminar(1)
        self.assertFalse(ok)
        self.assertIn("último Administrador", dao.ultimo_error)
        mock_con.rollback.assert_called()
        mock_con.commit.assert_not_called()

    @patch("Recursos.Menus.Compras.dbCompra.conectar")
    @patch("Recursos.Menus.Compras.dbCompra.obtener_sucursal")
    def test_compra_rollback_si_producto_no_existe_en_sucursal(self, mock_suc, mock_conectar):
        mock_suc.return_value = {"id": 1, "direccion": "CUCEI"}
        mock_con = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.side_effect = [
            {"siguiente_id": 5},
            None,  # SELECT id FROM productos ... FOR UPDATE no encontró el producto
        ]
        mock_cursor.fetchall.side_effect = [
            [],  # mapa_productos
            [],  # mapa_proveedores
        ]
        mock_con.cursor.return_value = mock_cursor
        mock_conectar.return_value = mock_con

        dao = dbCompra()
        ok, msg = dao.registrar_multiple(5, [(999, 1, 10, 200.0)], {})
        self.assertFalse(ok)
        self.assertIn("no encontrado", msg)
        mock_con.rollback.assert_called()
        mock_con.commit.assert_not_called()

    @patch("Recursos.Menus.Compras.email_service.smtplib.SMTP")
    def test_smtp_omite_conexion_si_falta_password(self, mock_smtp):
        with patch.object(email_service, "SMTP_PASS", ""):
            enviado = email_service._enviar_mensaje_smtp("cliente@ejemplo.mx", MagicMock())
            self.assertFalse(enviado)
            mock_smtp.assert_not_called()


class TestGeneracionFacturasCFDI(unittest.TestCase):

    def test_desglose_fiscal_iva_0_medicamentos_vs_16_otros(self):
        # 1 Medicamento de $100 (Tasa 0% IVA) + 1 Higiene de $116 ($100 base + $16 IVA 16%)
        productos = [
            ("Paracetamol 500mg", 1, 100.0, "Medicamento"),
            ("Jabón Antibacterial", 1, 116.0, "Higiene"),
        ]
        fiscal = calcular_desglose_fiscal_cfdi(productos, descuento=0.0)
        self.assertEqual(fiscal["base_tasa_0"], 100.0)
        self.assertEqual(fiscal["base_iva_16"], 100.0)
        self.assertEqual(fiscal["iva_16"], 16.0)
        self.assertEqual(fiscal["total_neto"], 216.0)

    def test_generar_pdf_venta_y_compra_sin_warnings_ni_ui(self):
        sucursal = {"id": 1, "direccion": "Blvd. Marcelino García Barragán 1421, 44430 Guadalajara, Jal."}
        productos_venta = [
            ("Paracetamol 500mg", 2, 100.0, "Medicamento"),
            ("Alcohol en Gel", 1, 58.0, "Higiene"),
        ]
        cliente_dict = {
            "nombre": "Juan Pérez López",
            "rfc": "PELJ900512AB1",
            "ciudad": "Guadalajara 44100",
            "correo": "juan@ejemplo.mx",
        }
        with warnings.catch_warnings(record=True) as capturados:
            warnings.simplefilter("always", DeprecationWarning)
            ruta_pdf_v = generar_factura_venta(
                cliente_dict,
                productos_venta,
                158.0,
                0.0,
                sucursal,
                folio=999,
                forma_pago="28 - Tarjeta de débito",
            )
            productos_compra = ["Producto: 1 - Paracetamol | Proveedor: Pisa | Cantidad: 10 | Subtotal: $150.00"]
            ruta_pdf_c = generar_factura_compra(888, productos_compra, 150.0, sucursal)

        dep_warnings = [w for w in capturados if issubclass(w.category, DeprecationWarning)]
        self.assertEqual(len(dep_warnings), 0, f"Se encontraron warnings deprecados: {[str(w.message) for w in dep_warnings]}")
        self.assertTrue(os.path.exists(ruta_pdf_v))
        self.assertTrue(os.path.exists(ruta_pdf_c))
        os.remove(ruta_pdf_v)
        os.remove(ruta_pdf_c)


if __name__ == "__main__":
    unittest.main()
