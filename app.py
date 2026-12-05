
# app.py — esto es un login por roles y un chatbot que contesta cosas fijas
# para correrlo: pip install flask, luego python app.py
# ocupa templates/login.html y templates/dashboard.html



import os

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify

from db import close_db

app = Flask(__name__)
app.secret_key = "clave_secreta_para_sesiones"
app.config["DATABASE"] = os.path.join(app.root_path, "mindbox.db")
app.teardown_appcontext(close_db)  # esto es como para que la sesión quede firmada; en un servidor de verdad iría aparte

# aquí están las cuentas, más o menos como si fuera una tablita: rol, usuario y sus datos
# se guarda en memoria, así que se pierde cada que se apaga el programa
USUARIOS_VALIDOS = {
    "estudiantes": {
        "rodrigo": {"password": "123", "nombre": "papas"},
        "juan": {"password": "26640281", "nombre": "Juan Angel Gutierrez"},
    },
    "personal": {
        "RFCDOC01": {"password": "RFC-CODDO1", "nombre": "Docente 01"},
        "RFCDOC02": {"password": "RFC-CODDO2", "nombre": "Docente 02"},
    },
    # aquí la llave va en singular, pero el formulario manda "aspirantes", por eso luego hay un if que lo corrige
    "aspirante": {
        "aspirante1": {"password": "f-260001", "nombre": "Aspirante 1"},
        "aspirante2": {"password": "f-260002", "nombre": "Aspirante 2"},
    },
}

# esto es lo que contesta el bot; no hay nada de IA, solo compara la frase tal cual
# por eso hay que escribir igualito a como está aquí, aunque antes se pasa todo a minúsculas
respuestas_bot = {
    "como te llamas": "Hola, mi nombre es Alfred; fui creado para ayudarte con tus consultas académicas en la carrera de IA.",
    "hola": "¡Hola! ¿Cómo estás hoy? ¿Ya tomaste café?",
    "adios": "Hasta luego, que duermas bien. Estoy para ayudarte, no dudes en regresar.",   # esta casi no se usa, porque más abajo se atrapan las despedidas
    "buenos dias": "Hola, buenos días.",
    "buenas tardes": "Hola, buenas tardes.",
    "buenas noches": "Hola, buenas noches.",
    "grasias": "No hay de qué, estoy aquí para ayudarte.",   # con la falta a propósito, así escribe la gente
    "gracias": "No hay de qué, estoy aquí para ayudarte.",
    "en que aula me toca": "Edificio C, aula 9.",
    "cual es mi horario": "Tu horario es de 7:00 am a 1:00 pm.",
    "horario": "Tu horario es de 7:00 am a 1:00 pm.",
    "a que hora salgo": "Sales a la 1:00 pm.",
    "salida": "Sales a la 1:00 pm.",
    "horario de salida de la escuela": "Sales a la 1:00 pm.",
    "a que hora entro": "Entras a las 7:00 am.",
    "entrada": "Entras a las 7:00 am.",
    "horario de entrada de a escuela": "Entras a las 7:00 am.",
}

# esta lista está aparte, nomás se ocupa cuando alguien pide la "lista de usuarios"
alumnos = {
    "26640281": "Juan Angel Gutierrez",
    "26640286": "Rodrigo Flores Rios",
    "26640294": "Manuel Bermudez Zarate",
    "26640283": "Andres Barron Aranda",
}


# aquí es el login; el GET es para ver el formulario y el POST para mandarlo
@app.route("/", methods=["GET", "POST"])
def login():
    if "usuario" in session:            # si ya había entrado, mejor lo pasamos al panel de una vez
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        rol = request.form.get("rol", "estudiantes")
        if rol == "aspirantes":         # esto es para que coincida con la llave del diccionario, que está en singular
            rol = "aspirante"

        matricula = request.form.get("username", "").strip()
        contrasena = request.form.get("password", "").strip()

        # esto nomás es para que el aviso diga matrícula, usuario o número de ficha según el rol
        etiquetas = {
            "estudiantes": ("tu matrícula", "Matrícula"),
            "personal": ("tu usuario", "Usuario"),
            "aspirante": ("tu número de ficha", "Número de ficha"),
        }
        etiquetas_min, etiquetas_may = etiquetas.get(rol, ("tu usuario", "Usuario"))

        if not matricula or not contrasena:     # si dejaron algo vacío
            flash(f"Por favor, ingresa {etiquetas_min} y contraseña.", "error")
            return redirect(url_for("login"))

        usuarios_rol = USUARIOS_VALIDOS.get(rol, {})
        datos_usuario = usuarios_rol.get(matricula)     # si no existe el rol o el usuario, queda en None

        # la contraseña se compara tal cual, sin cifrar ni nada
        if datos_usuario and datos_usuario["password"] == contrasena:
            session["usuario"] = matricula              # con estas tres cosas ya se considera que entró
            session["rol"] = rol
            session["nombre"] = datos_usuario["nombre"]
            return redirect(url_for("dashboard"))

        # el aviso no dice si falló el usuario o la contraseña, para no dar pistas
        flash(f"{etiquetas_may} o contraseña incorrecta, verifica tus datos.", "error")
        return redirect(url_for("login"))

    return render_template("login.html")


# el panel; si no hay sesión, lo regresa al login
@app.route("/dashboard")
def dashboard():
    if "usuario" not in session:
        flash("Debes iniciar sesión para acceder al chatbot.", "error")
        return redirect(url_for("login"))

    return render_template("dashboard.html", usuario=session["usuario"], rol=session["rol"], nombre=session["nombre"])


# aquí contesta el bot; como lo llama el JavaScript del chat, mejor devuelve 401 en vez de redirigir
@app.route("/chatbot", methods=["POST"])
def chatbot():
    if "usuario" not in session:
        return jsonify({"respuesta": "Sesión expirada, inicia sesión nuevamente."}), 401

    datos = request.get_json(silent=True) or {}     # con silent, si no llega JSON válido se queda en {} y no truena
    entrada_usuario = datos.get("mensaje", "").lower().strip()     # se pasa a minúsculas y se quitan espacios de los lados

    # las despedidas van primero, así que "adios" ya no alcanza a llegar a la tabla de arriba
    if entrada_usuario in ["salir", "adios", "chao", "bye", "hay te vez", "hasta la vista"]:
        respuesta = "¡Hasta luego! Mucho éxito en tu día, espero saludarte muy pronto."
    # este es aparte porque va armando el texto con los datos de la lista
    elif entrada_usuario == "lista de usuarios":
        lista = "\n".join([f"{num} - {nombre}" for num, nombre in alumnos.items()])
        respuesta = f"Lista oficial de alumnos del primer semestre en Ingeniería en Inteligencia Artificial:\n{lista}"
    elif entrada_usuario in respuestas_bot:
        respuesta = respuestas_bot[entrada_usuario]
    else:
        respuesta = "Lo siento, no entendí tu solicitud. ¿Puedes hacer una nueva pregunta por favor?"

    return jsonify({"respuesta": respuesta})        # siempre se regresa igual, en un JSON con la pura respuesta


@app.route("/logout")
def logout():
    session.clear()                                 # se borra todo lo de la sesión de un jalón
    flash("Has cerrado la sesión correctamente.", "success")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)     # debug es para que recargue solo y muestre los errores; en producción mejor quitarlo