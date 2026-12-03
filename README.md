# Sistema de Gestión Farmacia CUCEI — v1.0.0

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-green.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux-lightgrey.svg)
![CFDI](https://img.shields.io/badge/SAT%20México-CFDI%204.0-0d3b66.svg)

Aplicación de escritorio multi-sucursal desarrollada en **Python (Tkinter/ttk)** y **MySQL / MariaDB** para la gestión integral de farmacias: Punto de Venta (POS), facturación fiscal **CFDI 4.0**, inventario, compras a proveedores con correo automático, reportes/corte de caja y **Asistente Farmacéutico con IA (Google Gemini)**.

---

## Características de la Versión `1.0.0`

- **Integridad Transaccional ACID**: Ventas y compras multi-producto atómicas (`autocommit=False` + `SELECT ... FOR UPDATE`) que revierten completamente el inventario si falla cualquier artículo.
- **Seguridad y Control de Acceso (RBAC)**:
  - Roles: `Administrador` / `Admin`, `Gerente` y `Vendedor`.
  - Contraseñas con hash `SHA-256` (con migración transparente de usuarios legacy) y asistente seguro de primer inicio para crear el primer administrador cuando la BD está vacía.
- **Punto de Venta (POS) Avanzado + Asistente IA**:
  - Buscador rápido de productos en vivo, botón de venta rápida **Público General**, selector de **Forma de Pago SAT** (Efectivo, Débito, Crédito, Transferencia), **calculadora de cambio** y programa de puntos de fidelidad (10% de descuento al acumular $\ge 50$ puntos).
  - Asistente Farmacéutico con **Google Gemini** ejecutado en hilo secundario con acceso al catálogo y stock real de la sucursal.
- **Facturación CFDI 4.0 (Anexo 20 SAT México)**:
  - Diferenciación fiscal real: **Tasa 0% IVA para Medicamentos** (Art. 2-A LIVA) y **16% IVA para Higiene, Bebidas, Snacks y Otros**.
  - Incluye UUID v4, Código QR vectorial de verificación SAT, Sellos Digitales, Cadena Original e importe con letra en M.N.
  - **Reimpresión / Regeneración de PDFs** desde cualquier computadora conectada a la BD compartida.
- **Trabajo en Equipo Remoto con Pinggy.io**:
  - Scripts automáticos (`Compartir_BD_Pinggy.bat` y `Compartir_BD_Pinggy.sh`) + botón **Cambiar Túnel / BD** en Login, Menú Principal y barra superior de todas las pestañas.
  - Conexión TCP persistente y caché local de búsquedas para máxima velocidad en túneles remotos.
- **Centro de Reportes y Corte de Caja**:
  - Corte de Caja diario con filtro por rango de fechas (`Desde` / `Hasta`), 7 reportes analíticos y exportación a CSV.
- **Calidad de Software (SQA)**:
  - Logger rotativo (`logs/farmacia.log`), 28 pruebas unitarias automatizadas (`unittest`), auto-inicialización de carpetas/BD local y pipeline CI en GitHub Actions (Windows + Ubuntu).

---

## Inicio Rápido

### 1. En Windows
1. Asegúrate de tener **Python 3.11+** instalado y un servidor MySQL activo (XAMPP) con la base de datos `dbfarmacia` importada desde `Base de datos farmacia (plantilla).sql` (o pide el enlace de **Pinggy.io** a un compañero).
2. Haz doble clic en **`Ejecutable.bat`**.

### 2. En Linux
```bash
sudo apt install -y python3-tk python3-venv   # En Ubuntu/Debian
chmod +x Ejecutable.sh Compartir_BD_Pinggy.sh
./Ejecutable.sh
```

### 3. Compartir tu Base de Datos con el Equipo (Pinggy.io)
- **Windows:** Ejecuta `Compartir_BD_Pinggy.bat`
- **Linux:** Ejecuta `./Compartir_BD_Pinggy.sh`
- Comparte la URL `tcp://...` generada con tus compañeros; ellos solo deben pegarla en el botón **`Configurar Servidor / Pinggy`** dentro del Login o Menú Principal.

---

## Pruebas Automatizadas

```bash
python -m unittest discover -s tests -v
```

Consulta el **[Manual de Usuario y Guía de Atajos de Teclado](MANUAL_DE_USUARIO.md)** y la documentación técnica/arquitectónica en **[DOCUMENTACION.md](DOCUMENTACION.md)**.
