import hashlib
from ...conexion import conectar
from ...Servicios.logger import obtener_logger

logger = obtener_logger("farmacia.usuarios")


def hash_password(password):
    """Genera un hash SHA-256 truncado a 50 caracteres (compatible con VARCHAR(50) en la BD)."""
    return hashlib.sha256(str(password).encode("utf-8")).hexdigest()[:50]


class dbUsuario:

    def contar_usuarios(self):
        """Retorna el número total de usuarios registrados (para detectar instalación nueva)."""
        con = None
        try:
            con = conectar()
            if con is None:
                return -1
            cursor = con.cursor(dictionary=True)
            cursor.execute("SELECT COUNT(*) AS total FROM usuarios")
            row = cursor.fetchone()
            return int(row["total"]) if row else 0
        except Exception as e:
            logger.error("Error contar_usuarios: %s", e)
            return -1
        finally:
            if con:
                con.close()

    def login(self, usuario, password, sucursal_id):
        """
        Autentica al usuario por sucursal. Si el usuario tiene contraseña legacy en texto plano,
        la migra automáticamente a hash SHA-256 al iniciar sesión correctamente.
        """
        con = None
        try:
            con = conectar()
            if con is None:
                return None

            cursor = con.cursor(dictionary=True)
            pwd_hash = hash_password(password)
            sql = """
            SELECT id, nombre, rol, sucursal_id, password
            FROM usuarios
            WHERE usuario=%s AND (password=%s OR password=%s) AND sucursal_id=%s
            """
            cursor.execute(sql, (usuario, password, pwd_hash, sucursal_id))
            fila = cursor.fetchone()

            if fila:
                # Migración transparente de contraseñas legacy en texto plano a SHA-256
                if fila.get("password") == password and fila.get("password") != pwd_hash:
                    try:
                        cursor.execute(
                            "UPDATE usuarios SET password=%s WHERE id=%s",
                            (pwd_hash, fila["id"]),
                        )
                        con.commit()
                        logger.info("Contraseña del usuario '%s' migrada automáticamente a SHA-256.", usuario)
                    except Exception as mig_err:
                        logger.warning("No se pudo migrar hash de usuario '%s': %s", usuario, mig_err)
                        con.rollback()

                return {
                    "id": fila["id"],
                    "nombre": fila["nombre"],
                    "rol": fila["rol"],
                    "sucursal_id": fila["sucursal_id"],
                }
            return None
        except Exception as e:
            logger.error("Error login usuario '%s': %s", usuario, e)
            return None
        finally:
            if con:
                con.close()

    def obtener_todos(self):
        con = None
        try:
            con = conectar()
            if con is None:
                return []
            cursor = con.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT u.id, u.nombre, u.usuario, u.rol, u.sucursal_id, s.direccion AS sucursal_nombre
                FROM usuarios u
                LEFT JOIN sucursales s ON u.sucursal_id = s.id
                ORDER BY u.id ASC
                """
            )
            return cursor.fetchall()
        except Exception as e:
            logger.error("Error obtener_todos usuarios: %s", e)
            return []
        finally:
            if con:
                con.close()

    def buscar_por_texto(self, texto):
        con = None
        try:
            con = conectar()
            if con is None:
                return []
            cursor = con.cursor(dictionary=True)
            like = f"%{texto}%"
            cursor.execute(
                """
                SELECT u.id, u.nombre, u.usuario, u.rol, u.sucursal_id, s.direccion AS sucursal_nombre
                FROM usuarios u
                LEFT JOIN sucursales s ON u.sucursal_id = s.id
                WHERE u.nombre LIKE %s OR u.usuario LIKE %s OR u.rol LIKE %s
                ORDER BY u.id ASC
                """,
                (like, like, like),
            )
            return cursor.fetchall()
        except Exception as e:
            logger.error("Error buscar_por_texto usuarios: %s", e)
            return []
        finally:
            if con:
                con.close()

    def insertar(self, nombre, usuario, password, rol, sucursal_id):
        con = None
        try:
            con = conectar()
            if con is None:
                return False, "Sin conexión a la base de datos"
            cursor = con.cursor()
            pwd_hash = hash_password(password)
            cursor.execute(
                """
                INSERT INTO usuarios (nombre, usuario, password, rol, sucursal_id)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (nombre, usuario, pwd_hash, rol, sucursal_id),
            )
            con.commit()
            logger.info("Usuario '%s' (%s) registrado en sucursal %s.", usuario, rol, sucursal_id)
            return True, "Usuario registrado correctamente"
        except Exception as e:
            if con:
                con.rollback()
            logger.error("Error insertar usuario '%s': %s", usuario, e)
            return False, f"No se pudo registrar el usuario (verifique que el usuario no esté duplicado): {e}"
        finally:
            if con:
                con.close()

    def actualizar(self, id_usuario, nombre, usuario, password, rol, sucursal_id):
        con = None
        try:
            con = conectar()
            if con is None:
                return False, "Sin conexión a la base de datos"
            cursor = con.cursor()
            if password and str(password).strip():
                pwd_hash = hash_password(password)
                cursor.execute(
                    """
                    UPDATE usuarios
                    SET nombre=%s, usuario=%s, password=%s, rol=%s, sucursal_id=%s
                    WHERE id=%s
                    """,
                    (nombre, usuario, pwd_hash, rol, sucursal_id, id_usuario),
                )
            else:
                cursor.execute(
                    """
                    UPDATE usuarios
                    SET nombre=%s, usuario=%s, rol=%s, sucursal_id=%s
                    WHERE id=%s
                    """,
                    (nombre, usuario, rol, sucursal_id, id_usuario),
                )
            con.commit()
            logger.info("Usuario ID=%s actualizado correctamente.", id_usuario)
            return True, "Usuario actualizado correctamente"
        except Exception as e:
            if con:
                con.rollback()
            logger.error("Error actualizar usuario ID=%s: %s", id_usuario, e)
            return False, f"No se pudo actualizar el usuario: {e}"
        finally:
            if con:
                con.close()

    def eliminar(self, id_usuario):
        self.ultimo_error = ""
        con = None
        try:
            con = conectar()
            if con is None:
                self.ultimo_error = "Sin conexión a la base de datos."
                return False
            cursor = con.cursor(dictionary=True)
            cursor.execute("SELECT rol FROM usuarios WHERE id=%s", (id_usuario,))
            objetivo = cursor.fetchone()
            if not objetivo:
                self.ultimo_error = "Usuario no encontrado."
                return False

            rol_obj = str(objetivo.get("rol") or "").strip().lower()
            if rol_obj in ("administrador", "admin"):
                cursor.execute(
                    "SELECT COUNT(*) AS total FROM usuarios WHERE LOWER(rol) IN ('administrador', 'admin')"
                )
                fila_cnt = cursor.fetchone()
                total_admins = int(fila_cnt["total"]) if fila_cnt else 0
                if total_admins <= 1:
                    con.rollback()
                    self.ultimo_error = "No se puede eliminar el último Administrador del sistema."
                    logger.warning("Intento bloqueado de eliminar al último Administrador (ID=%s).", id_usuario)
                    return False

            cursor.execute("DELETE FROM usuarios WHERE id=%s", (id_usuario,))
            con.commit()
            eliminado = cursor.rowcount > 0
            if eliminado:
                logger.info("Usuario ID=%s eliminado.", id_usuario)
            return eliminado
        except Exception as e:
            if con:
                con.rollback()
            self.ultimo_error = f"No se pudo eliminar el usuario: {e}"
            logger.error("Error eliminar usuario ID=%s: %s", id_usuario, e)
            return False
        finally:
            if con:
                con.close()
