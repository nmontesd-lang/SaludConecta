from flask import Blueprint, render_template, request, redirect, flash
from Models.usuario_model import UsuarioModel
from utils.decorators import login_required, acceso_requerido

usuario_bp = Blueprint("usuario", __name__)

# Listar usuarios
@usuario_bp.route("/usuarios")
@login_required
@acceso_requerido(["Ver Usuarios"])
def listar_usuarios():
    usuario_model = UsuarioModel()
    usuarios = usuario_model.get_all()
    return render_template("usuarios.html", usuarios=usuarios)

# Crear usuario
@usuario_bp.route("/usuarios/crear", methods=["GET", "POST"])
@login_required
@acceso_requerido(["Crear Usuario"])
def crear_usuario():
    usuario_model = UsuarioModel()

    # Obtener lista de roles
    cursor = usuario_model.conn.cursor()
    cursor.execute("SELECT Cod_Rol, Descripcion_Rol FROM Rol")
    roles = cursor.fetchall()

    if request.method == "POST":
        usuario = request.form["usuario"]
        correo = request.form["correo"]
        contrasenia = request.form["contrasenia"]
        cod_rol = int(request.form["rol"])
        usuario_model.create(usuario, correo, contrasenia, cod_rol)
        flash("Usuario creado con éxito")
        return redirect("/usuarios")
    
    return render_template("usuario_form.html", accion="Crear", roles=roles)

# Actualizar usuario
@usuario_bp.route("/usuarios/editar/<int:id>", methods=["GET", "POST"])
@login_required
@acceso_requerido(["Actualizar Usuario"])
def editar_usuario(id):
    usuario_model = UsuarioModel()
    usuario = usuario_model.get_by_id(id)
    if not usuario:
        flash("Usuario no encontrado")
        return redirect("/usuarios")

    cursor = usuario_model.conn.cursor()
    cursor.execute("SELECT Cod_Rol, Descripcion_Rol FROM Rol")
    roles = cursor.fetchall()

    cursor.execute("SELECT cod_rol FROM Usuario_Rol WHERE cod_usuario=?", (id,))
    usuario_rol = cursor.fetchone()[0]

    if request.method == "POST":
        nombre = request.form["usuario"]
        correo = request.form["correo"]
        contrasenia = request.form.get("contrasenia") or None
        cod_rol = int(request.form["rol"])

        usuario_model.update(id, nombre, correo, contrasenia)
        cursor.execute("UPDATE Usuario_Rol SET cod_rol=? WHERE cod_usuario=?", (cod_rol, id))
        usuario_model.conn.commit()

        flash("Usuario actualizado con éxito")
        return redirect("/usuarios")

    return render_template(
        "usuario_form.html",
        accion="Editar",
        usuario=usuario,
        roles=roles,
        usuario_rol=usuario_rol
    )

# Eliminar usuario
@usuario_bp.route("/usuarios/eliminar/<int:id>")
@login_required
@acceso_requerido(["Eliminar Usuario"])
def eliminar_usuario(id):
    usuario_model = UsuarioModel()
    try:
        # Eliminar roles asociados primero
        cursor = usuario_model.conn.cursor()
        cursor.execute("DELETE FROM Usuario_Rol WHERE cod_usuario=?", (id,))
        # Luego eliminar usuario
        cursor.execute("DELETE FROM Usuario WHERE Cod_Usuario=?", (id,))
        usuario_model.conn.commit()
        flash("Usuario eliminado con éxito")
    except Exception as e:
        flash(f"No se pudo eliminar el usuario: {e}")
    return redirect("/usuarios")
