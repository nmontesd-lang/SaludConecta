from database import get_connection

class UsuarioModel:
    def __init__(self):
        self.conn = get_connection()

    # Obtener todos los usuarios
    def get_all(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT Cod_Usuario, usuario, Correo FROM Usuario")
        return cursor.fetchall()

    # Obtener usuario por ID
    def get_by_id(self, cod_usuario):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM Usuario WHERE Cod_Usuario=?", (cod_usuario,))
        return cursor.fetchone()

    # Crear usuario + asignar rol
    def create(self, usuario, correo, contrasenia, cod_rol):
        cursor = self.conn.cursor()

        # Verificar correo duplicado
        cursor.execute("SELECT COUNT(*) FROM Usuario WHERE Correo=?", (correo,))
        if cursor.fetchone()[0] > 0:
            raise ValueError("El correo ya está registrado.")

        # Insertar usuario y obtener ID
        cursor.execute("""
            INSERT INTO Usuario (usuario, Correo, Contrasenia)
            OUTPUT INSERTED.Cod_Usuario
            VALUES (?, ?, ?)
        """, (usuario, correo, contrasenia))
        cod_usuario = cursor.fetchone()[0]

        if cod_usuario is None:
            raise ValueError("No se pudo obtener el ID del usuario recién creado.")

        # Asignar rol
        cursor.execute("""
            INSERT INTO Usuario_Rol (cod_usuario, cod_rol) VALUES (?, ?)
        """, (cod_usuario, cod_rol))

        self.conn.commit()
        return cod_usuario

    # Actualizar usuario
    def update(self, cod_usuario, usuario, correo, contrasenia=None):
        cursor = self.conn.cursor()
        if contrasenia:
            cursor.execute("""
                UPDATE Usuario SET usuario=?, Correo=?, Contrasenia=? WHERE Cod_Usuario=?
            """, (usuario, correo, contrasenia, cod_usuario))
        else:
            cursor.execute("""
                UPDATE Usuario SET usuario=?, Correo=? WHERE Cod_Usuario=?
            """, (usuario, correo, cod_usuario))
        self.conn.commit()

    # Eliminar usuario
    def delete(self, cod_usuario):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM Usuario WHERE Cod_Usuario=?", (cod_usuario,))
        self.conn.commit()

    # Login simple
    def login(self, correo, contrasenia):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT u.Cod_Usuario, u.usuario, u.Correo, u.Contrasenia
            FROM Usuario u
            WHERE u.Correo=? AND u.Contrasenia=?
        """, (correo, contrasenia))
        usuario = cursor.fetchone()
        if not usuario:
            return None

        cod_usuario = usuario[0]

        # Roles
        cursor.execute("""
            SELECT r.Cod_Rol, r.Descripcion_Rol
            FROM Usuario_Rol ur
            JOIN Rol r ON ur.cod_rol = r.Cod_Rol
            WHERE ur.cod_usuario=?
        """, (cod_usuario,))
        roles = cursor.fetchall()

        # Accesos
        cursor.execute("""
            SELECT DISTINCT a.Cod_Acceso, a.Descripcion_Acceso
            FROM Usuario_Rol ur
            JOIN Rol_Acceso ra ON ur.cod_rol = ra.cod_rol
            JOIN Acceso a ON ra.cod_acceso = a.Cod_Acceso
            WHERE ur.cod_usuario=?
        """, (cod_usuario,))
        accesos = cursor.fetchall()

        return {
            "id": usuario[0],
            "usuario": usuario[1],
            "correo": usuario[2],
            "roles": [r[1] for r in roles],
            "accesos": [a[1] for a in accesos]
        }
