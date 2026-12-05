
import os
import unicodedata

from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import check_password_hash

from db import close_db, get_db

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]
app.config["DATABASE"] = os.path.join(app.root_path, "mindbox.db")
app.teardown_appcontext(close_db)


def normalizar(texto):
    """Minúsculas, sin acentos y sin signos, para comparar parejo."""
    texto = unicodedata.normalize("NFKD", texto.lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return "".join(c for c in texto if c.isalnum() or c.isspace()).strip()


DESPEDIDAS = ("salir", "adios", "chao", "bye", "hay te vez", "hasta la vista")

RESPUESTAS = [
    (("hola", "buen dia", "que tal"), "¡Hola! ¿Cómo estás hoy? ¿Ya tomaste café?"),
    (("como te llamas", "quien eres"), "Hola, mi nombre es Alfred; fui creado para ayudarte con tus consultas académicas en la carrera de IA."),
    (("buenos dias",), "Hola, buenos días."),
    (("buenas tardes",), "Hola, buenas tardes."),
    (("buenas noches",), "Hola, buenas noches."),
    (("gracias", "grasias"), "No hay de qué, estoy aquí para ayudarte."),
    (("universidad", "instituto", "campus"), "El ITLP es el Instituto Tecnológico de la Piedad."),
    (("semestre",), "Vas en primer semestre."),
    (("carrera", "carrera de ia", "inteligencia artificial"), "Estudias Ingeniería en Inteligencia Artificial en el ITLP."),
    (("en que aula me toca", "aula"), "Edificio C, aula 9."),
    (("cual es mi horario", "horario", "a que hora salgo", "salida"), "Tu horario es de 7:00 am a 1:00 pm."),
    (("a que hora entro", "entrada"), "Entras a las 7:00 am."),
]


@app.route("/", methods=["GET", "POST"])
def login():
    if "usuario" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        rol = request.form.get("rol", "estudiantes")
        matricula = request.form.get("username", "").strip()
        contrasena = request.form.get("password", "")

        etiquetas = {
            "estudiantes": ("tu matrícula", "Matrícula"),
            "personal": ("tu usuario", "Usuario"),
            "aspirantes": ("tu número de ficha", "Número de ficha"),
            "admin": ("tu usuario", "Usuario"),
        }
        etiqueta_min, etiqueta_may = etiquetas.get(rol, ("tu usuario", "Usuario"))

        if not matricula or not contrasena:
            flash(f"Por favor, ingresa {etiqueta_min} y contraseña.", "error")
            return redirect(url_for("login"))

        db = get_db()
        fila = db.execute(
            "SELECT * FROM usuarios WHERE usuario = ? AND rol = ?",
            (matricula, rol),
        ).fetchone()

        if fila and check_password_hash(fila["password_hash"], contrasena):
            session["usuario"] = fila["usuario"]
            session["rol"] = fila["rol"]
            session["nombre"] = fila["nombre"]
            session["usuario_id"] = fila["id"]
            return redirect(url_for("dashboard"))

        flash(f"{etiqueta_may} o contraseña incorrecta, verifica tus datos.", "error")
        return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "usuario_id" not in session:
        session.clear()
        flash("Debes iniciar sesión para acceder al chatbot.", "error")
        return redirect(url_for("login"))

    db = get_db()
    historial = db.execute(
        "SELECT emisor, texto FROM mensajes WHERE usuario_id = ? ORDER BY id",
        (session["usuario_id"],),
    ).fetchall()

    return render_template(
        "dashboard.html",
        usuario=session["usuario"],
        rol=session["rol"],
        nombre=session["nombre"],
        historial=historial,
    )


@app.route("/chatbot", methods=["POST"])
def chatbot():
    if "usuario_id" not in session:
        return jsonify({"respuesta": "Sesión expirada, inicia sesión nuevamente."}), 401

    datos = request.get_json(silent=True) or {}
    original = datos.get("mensaje", "").strip()
    entrada = normalizar(original)

    if not entrada:
        return jsonify({"respuesta": "Escríbeme algo y con gusto te ayudo."})

    db = get_db()

    if entrada in DESPEDIDAS:
        respuesta = "¡Hasta luego! Mucho éxito en tu día, espero saludarte pronto."
    elif entrada in ("lista de usuarios", "lista de alumnos"):
        filas = db.execute(
            "SELECT numero_control, nombre FROM alumnos ORDER BY numero_control"
        ).fetchall()
        lista = "\n".join(f"{f['numero_control']} - {f['nombre']}" for f in filas)
        respuesta = f"Lista oficial de alumnos del primer semestre:\n{lista}"
    elif entrada.isdigit():
        fila = db.execute(
            "SELECT nombre FROM alumnos WHERE numero_control = ?", (entrada,)
        ).fetchone()
        respuesta = (
            f"{entrada} - {fila['nombre']}"
            if fila
            else f"No encontré el número de control {entrada}."
        )
    else:
        respuesta = next(
            (r for sinonimos, r in RESPUESTAS if entrada in sinonimos), None
        )
        if respuesta is None:
            respuesta = "Lo siento, no entendí tu solicitud. ¿Puedes hacer una nueva pregunta?"

    db.execute(
        "INSERT INTO mensajes (usuario_id, emisor, texto) VALUES (?, 'user', ?)",
        (session["usuario_id"], original),
    )
    db.execute(
        "INSERT INTO mensajes (usuario_id, emisor, texto) VALUES (?, 'bot', ?)",
        (session["usuario_id"], respuesta),
    )
    db.commit()

    return jsonify({"respuesta": respuesta})


@app.route("/logout")
def logout():
    session.clear()
    flash("Has cerrado la sesión correctamente.", "success")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)