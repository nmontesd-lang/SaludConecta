from functools import wraps
from flask import session, redirect, flash

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "usuario" not in session:
            flash("Debes iniciar sesión primero")
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function

def acceso_requerido(permisos):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if "accesos" not in session:
                flash("Acceso denegado")
                return redirect("/login")
            # Verificamos que al menos un permiso coincida
            if not any(p in session["accesos"] for p in permisos):
                flash("No tienes permisos para acceder aquí")
                return redirect("/usuarios")
            return f(*args, **kwargs)
        return decorated_function
    return decorator
