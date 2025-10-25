from flask import Blueprint, render_template, request, redirect, session, flash
from Models.usuario_model import UsuarioModel

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/", methods=["GET", "POST"])
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        correo = request.form["correo"]
        contrasenia = request.form["contrasenia"]
        user = UsuarioModel().login(correo, contrasenia)
        if user:
            session["usuario"] = user["usuario"]
            session["correo"] = user["correo"]
            session["roles"] = user["roles"]
            session["accesos"] = user["accesos"]
            flash(f"Bienvenido, {user['usuario']}")
            return redirect("/dashboard")
        else:
            flash("Credenciales inválidas")
    return render_template("login.html")

@auth_bp.route("/dashboard")
def dashboard():
    if "usuario" not in session:
        return redirect("/login")
    return render_template("dashboard.html")

@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect("/login")
