from flask import Flask
from Controllers.auth_controller import auth_bp
from Controllers.usuario_controller import usuario_bp

app = Flask(__name__)
app.secret_key = "clave_secreta_segura"

# Blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(usuario_bp)

# Ruta principal redirige al login
@app.route("/")
def index():
    return auth_bp.send_static_file('login.html')  # Redirige a login

if __name__ == "__main__":
    app.run(debug=True)
