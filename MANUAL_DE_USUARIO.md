# Manual de Usuario — Sistema de Gestión Farmacia CUCEI (`v1.0.0`)

Bienvenido al **Manual de Uso Oficial** del **Sistema de Gestión Farmacia CUCEI**. Esta guía explica paso a paso cómo instalar, iniciar sesión, conectarse en equipo mediante Pinggy.io, operar cada módulo y aprovechar todos los **atajos de teclado** para agilizar el trabajo diario en mostrador.

---

## Tabla de Contenido
1. [Requisitos e Inicio Rápido (Windows y Linux)](#1-requisitos-e-inicio-rápido-windows-y-linux)
2. [Conexión Local o Remota con Túnel Pinggy.io](#2-conexión-local-o-remota-con-túnel-pinggyio)
3. [Inicio de Sesión y Roles de Usuario](#3-inicio-de-sesión-y-roles-de-usuario)
4. [Guía Completa de Atajos de Teclado](#4-guía-completa-de-atajos-de-teclado)
5. [Guía de Uso Módulo por Módulo](#5-guía-de-uso-módulo-por-módulo)
   - [5.1 Punto de Venta (POS) y Asistente Farmacéutico IA](#51-punto-de-venta-pos-y-asistente-farmacéutico-ia)
   - [5.2 Gestión de Clientes y Puntos de Fidelidad](#52-gestión-de-clientes-y-puntos-de-fidelidad)
   - [5.3 Inventario de Productos y Alertas de Stock](#53-inventario-de-productos-y-alertas-de-stock)
   - [5.4 Compras a Proveedores](#54-compras-a-proveedores)
   - [5.5 Historial y Reimpresión de Facturas CFDI 4.0](#55-historial-y-reimpresión-de-facturas-cfdi-40)
   - [5.6 Centro de Reportes y Corte de Caja](#56-centro-de-reportes-y-corte-de-caja)
   - [5.7 Proveedores, Usuarios y Sucursales (Administrador)](#57-proveedores-usuarios-y-sucursales-administrador)
6. [Solución de Problemas Frecuentes](#6-solución-de-problemas-frecuentes)

---

## 1. Requisitos e Inicio Rápido (Windows y Linux)

### En Windows
1. Tener instalado **Python 3.11 o superior**.
2. Si usarás base de datos local, enciende **MySQL en XAMPP** e importa el archivo `Base de datos farmacia (plantilla).sql` en una base de datos llamada `dbfarmacia`. *(Si te conectarás a la base de datos de un compañero mediante Pinggy.io, no necesitas instalar XAMPP).*
3. Haz doble clic en **`Ejecutable.bat`**. La primera vez creará automáticamente el entorno virtual (`Librerias/`) e instalará todas las dependencias.

### En Linux
1. Instala Tkinter y `venv` (ejemplo para Ubuntu/Debian/Mint):
   ```bash
   sudo apt update && sudo apt install -y python3-tk python3-venv
   ```
2. Ejecuta el lanzador automático:
   ```bash
   chmod +x Ejecutable.sh Compartir_BD_Pinggy.sh
   ./Ejecutable.sh
   ```

---

## 2. Conexión Local o Remota con Túnel Pinggy.io

El sistema permite que varios compañeros trabajen en tiempo real sobre una misma base de datos MySQL sin necesidad de configurar servidores externos.

### Si TÚ compartes tu base de datos (Anfitrión con XAMPP/MySQL):
1. Enciende MySQL en el puerto `3306`.
2. Ejecuta **`Compartir_BD_Pinggy.bat`** (Windows) o **`./Compartir_BD_Pinggy.sh`** (Linux).
3. Espera 2–3 segundos hasta que aparezca en pantalla una dirección que empieza con **`tcp://...a.free.pinggy.link:XXXXX`**.
4. Comparte ese enlace `tcp://...` con tus compañeros y **mantén abierta esa ventana** mientras trabajen.

### Si TÚ te conectas a la base de datos de un compañero (Cliente):
1. Abre la aplicación.
2. En el **Login**, haz clic en **`Configurar Servidor / Pinggy`** (o presiona **`Ctrl + P`** dentro del Menú Principal o desde cualquier pestaña abierta).
3. Pega el enlace `tcp://...` completo y haz clic en **`Conectar / Cambiar Túnel`**.
4. El sistema validará la conexión y sincronizará automáticamente las sucursales disponibles. Si deseas volver a trabajar en tu propia PC más adelante, haz clic en **`Usar Localhost (3306)`**.

---

## 3. Inicio de Sesión y Roles de Usuario

1. Selecciona la **Sucursal Activa** en el desplegable superior del Login.
2. Escribe tu **Usuario** y presiona **`Enter`** para saltar a **Contraseña**.
3. Puedes pulsar el botón **`Ver`** para comprobar tu contraseña escrita y presionar **`Enter`** para ingresar.
4. **Primer inicio en BD vacía**: Si la base de datos es nueva y aún no tiene usuarios registrados, el sistema abrirá automáticamente el asistente **Crear Primer Administrador** para registrar tu cuenta segura con cifrado `SHA-256`.

### Permisos por Rol
| Rol | Módulos Habilitados |
| :--- | :--- |
| **Vendedor** | Punto de Venta (`F1`), Asistente IA (`Ctrl+I`), Clientes (`F2`) |
| **Gerente** | Todo lo anterior + Productos (`F3`), Compras (`F4`), Facturas (`F5`), Reportes y Corte de Caja (`F6`) |
| **Administrador / Admin** | Acceso total + Proveedores (`F7`), Usuarios y Permisos (`F8`), Sucursales (`F9`) |

---

## 4. Guía Completa de Atajos de Teclado

El sistema está diseñado para operarse casi completamente desde el teclado. Puedes consultar esta misma tabla dentro del programa en cualquier momento presionando **`F12`**.

### A. Navegación Global (Funcionan en el Menú y en cualquier pestaña)

| Atajo | Acción |
| :--- | :--- |
| **`F1`** | Abrir **Punto de Venta (POS)** |
| **`F2`** | Abrir **Gestión de Clientes** |
| **`F3`** | Abrir **Inventario de Productos** *(Gerente / Admin)* |
| **`F4`** | Abrir **Compras a Proveedor** *(Gerente / Admin)* |
| **`F5`** | Abrir **Historial y Visor de Facturas** *(Gerente / Admin)* |
| **`F6`** | Abrir **Centro de Reportes y Corte de Caja** *(Gerente / Admin)* |
| **`F7`** | Abrir **Directorio de Proveedores** *(Admin)* |
| **`F8`** | Abrir **Gestión de Usuarios y Roles** *(Admin)* |
| **`F9`** | Abrir **Administración de Sucursales** *(Admin)* |
| **`Ctrl + P`** | Abrir diálogo para **Conectar / Cambiar Túnel Pinggy.io o Servidor BD** |
| **`F12`** | Abrir ventana flotante con la **Guía de Atajos de Teclado** |
| **`Esc`** | Cerrar la pestaña o diálogo actual y volver al Menú Principal |

### B. Acciones Rápidas dentro de cada Módulo

| Atajo | Módulos donde aplica | Acción |
| :--- | :--- | :--- |
| **`Ctrl + F`** | POS, Clientes, Productos, Proveedores, Usuarios, Sucursales, Reportes | Enfoca y selecciona inmediatamente el campo de búsqueda o filtro |
| **`Ctrl + S`** o **`Ctrl + Enter`** | Todos los formularios, POS, Compras y Reportes | **Guarda / Actualiza** el registro, **Cobra** la venta en POS, **Envía** la orden de compra o **Exporta a CSV** en Reportes |
| **`Ctrl + L`** | POS, Compras y todos los formularios CRUD | Limpia los campos del formulario o vacía el carrito actual |
| **`Enter`** (en *Cantidad*) | Punto de Venta (POS) y Compras | Agrega al carrito el producto seleccionado con la cantidad escrita |
| **`Supr` (`Delete`)** | Punto de Venta (POS) y Compras | Quita el producto seleccionado de la tabla del carrito |
| **`Ctrl + G`** | Punto de Venta (POS) | Selecciona al instante el cliente **Público en General** para venta rápida |
| **`Ctrl + I`** | Punto de Venta (POS) | Abre la ventana del **Asistente Farmacéutico IA (Gemini)** |
| **`Enter`** / **Doble clic** / **`Ctrl + O`** | Historial de Facturas | Abre (o regenera desde MySQL) el archivo PDF CFDI 4.0 de la factura seleccionada |
| **`Ctrl + E`** | Centro de Reportes | Exporta el reporte visible en pantalla a un archivo `.csv` compatible con Excel |

---

## 5. Guía de Uso Módulo por Módulo

### 5.1 Punto de Venta (POS) y Asistente Farmacéutico IA (`F1`)
1. **Selecciona un cliente** en el desplegable o presiona **`Ctrl + G`** (botón *Público General*). En pantalla verás sus puntos acumulados:
   - Si tiene **50 puntos o más**, se aplica automáticamente un **10% de descuento** en el total y sus puntos se reinician a `0`.
   - Si tiene menos de 50 puntos, acumula automáticamente **+2 puntos por cada $100.00 MXN** de compra (por ejemplo, `$250` suman `+4` puntos).
2. **Busca el producto**: Presiona **`Ctrl + F`**, escribe parte del nombre o categoría para filtrar y selecciónalo. El cursor saltará automáticamente a **Cantidad**.
3. **Añade al carrito**: Escribe la cantidad y presiona **`Enter`**.
   - Si el producto requiere **receta médica**, aparecerá una confirmación obligatoria antes de agregarlo.
   - El sistema verifica stock en tiempo real y evita vender más unidades de las disponibles.
4. **Forma de Pago y Cambio**: Elige la forma de pago SAT (`01 - Efectivo`, `28 - Tarjeta de débito`, `04 - Tarjeta de crédito`, `03 - Transferencia`). Si es efectivo, ingresa el monto recibido en *Efectivo Recibido ($)* para ver el **Cambio** exacto.
5. **Confirmar Venta**: Haz clic en **`Confirmar y Realizar Venta`** o presiona **`Ctrl + S` / `Ctrl + Enter`**.
   - La venta se registra de forma atómica (ACID), descuenta inventario, genera la **Factura CFDI 4.0 en PDF** en `Facturas/Ventas/` y, si el cliente tiene correo registrado, le envía el PDF automáticamente en segundo plano.
6. **Asistente Farmacéutico IA (`Ctrl + I`)**: Permite consultar síntomas, contraindicaciones o recomendaciones. La IA recibe el inventario y stock actual de tu sucursal para sugerir productos disponibles.

### 5.2 Gestión de Clientes y Puntos de Fidelidad (`F2`)
- **Registrar nuevo**: Con los campos limpios (`Ctrl + L`), llena Nombre y Teléfono (obligatorios) más Correo, RFC, Ciudad y Puntos; guarda con **`Ctrl + S`**.
- **Buscar y editar**: Presiona **`Ctrl + F`** y escribe nombre, RFC, teléfono o ciudad (el filtrado es instantáneo en memoria). Haz clic en una fila de la tabla para cargarla en modo *Edición*, modifica los datos y guarda con **`Ctrl + S`**.

### 5.3 Inventario de Productos y Alertas de Stock (`F3`)
- Muestra exclusivamente los productos de la **Sucursal Activa**.
- Las filas resaltadas en **rojo claro** indican **Stock Bajo ($\le 5$ unidades)**.
- Al indicar la categoría:
  - **`Medicamento`** tributará automáticamente con **Tasa 0% IVA** en las facturas CFDI 4.0 (conforme al Art. 2-A de la LIVA en México).
  - **`Higiene`, `Bebidas`, `Snacks`, `Otro`** desglosarán **IVA 16%**.
- Marca la casilla **`¿Requiere receta médica?`** para activar el candado sanitario en el Punto de Venta.

### 5.4 Compras a Proveedores (`F4`)
1. Selecciona un producto (el sistema carga automáticamente su proveedor y precio de compra).
2. Ingresa la cantidad y presiona **`Enter`** para sumarlo a la orden de compra.
3. Puedes agregar productos de varios proveedores en una misma orden.
4. Presiona **`Ctrl + S`** o **`Confirmar y Enviar Pedido`**: se incrementa el stock en la sucursal, se genera el comprobante PDF en `Facturas/Compras/` y se envía un correo de pedido a cada proveedor en segundo plano.

### 5.5 Historial y Reimpresión de Facturas CFDI 4.0 (`F5`)
- Filtra las facturas emitidas en tu sucursal por **`Todas`**, **`Venta`** o **`Compra`**.
- Al seleccionar una factura en la tabla superior, la tabla inferior muestra el desglose exacto de productos, cantidades y montos.
- **Abrir o Reimprimir PDF**: Haz **doble clic** sobre una factura (o presiona **`Enter`** / **`Ctrl + O`**). Si el PDF existe en tu PC lo abre de inmediato; si la venta se hizo desde otra computadora por Pinggy, **regenera el PDF CFDI 4.0 desde MySQL automáticamente** y lo abre en tu visor PDF.

### 5.6 Centro de Reportes y Corte de Caja (`F6`)
- **Filtro por fechas**: Ingresa *Desde* y *Hasta* en formato `YYYY-MM-DD`, o haz clic en **`Solo Hoy`** / **`Todo el Historial`**.
- **Reportes disponibles**:
  1. **Corte de Caja (Balance Diario)**: Tickets, unidades, ingresos por ventas, egresos por compras, balance neto y fila `TOTAL PERIODO`.
  2. **Ventas por Fecha**
  3. **Compras por Fecha**
  4. **Mayores Ventas (Folios agrupados por cliente)**
  5. **Productos Más Vendidos**
  6. **Alerta de Stock Crítico ($\le 5$ unidades)**
  7. **Clientes por Ciudad**
- **Exportar a Excel/CSV**: Presiona **`Ctrl + E`** o **`Ctrl + S`** para guardar el reporte activo en formato `.csv`.

### 5.7 Proveedores, Usuarios y Sucursales (Solo Administrador)
- **Proveedores (`F7`)**: Administra nombre, correo de pedidos (usado al enviar órdenes de compra), teléfono y dirección.
- **Usuarios (`F8`)**: Crea, edita o elimina empleados asignándoles un rol (`Administrador`, `Gerente`, `Vendedor`) y una sucursal. Las contraseñas se almacenan cifradas con `SHA-256`. Si dejas el campo contraseña vacío al editar, conserva la actual.
- **Sucursales (`F9`)**: Alta, edición y eliminación de sucursales físicas.

---

## 6. Solución de Problemas Frecuentes

- **Error de conexión a MySQL (`Can't connect to MySQL server`)**:
  - Si trabajas en local, verifica que **MySQL esté iniciado en XAMPP** y pulsa `Configurar Servidor / Pinggy` $\rightarrow$ `Usar Localhost (3306)`.
  - Si trabajas con un compañero por Pinggy, pídele que verifique que su ventana de `Compartir_BD_Pinggy.bat/.sh` siga abierta y que te pase la URL `tcp://...` actualizada (cambia cada vez que se reinicia el túnel).
- **El Asistente IA dice "API Key no detectada"**:
  - Copia `.env.example` a `.env` en la raíz del proyecto (o `Gemini_api.env.example` a `Gemini_api.env` en `Recursos/Menus/Ventas/`) y pega tu clave de Google Gemini en `GEMINI_API_KEY=...`.
- **¿Dónde revisar errores técnicos detallados?**
  - La aplicación guarda automáticamente un registro rotativo de eventos y errores en la carpeta **`logs/farmacia.log`**.
