def login(client, usuario="juan", contrasena="26640281", rol="estudiantes"):
    return client.post(
        "/", data={"username": usuario, "password": contrasena, "rol": rol}
    )


def test_login_valido(client):
    r = login(client)
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/dashboard")


def test_login_password_incorrecta(client):
    r = login(client, contrasena="mal")
    assert r.headers["Location"].endswith("/")


def test_login_rol_equivocado(client):
    r = login(client, rol="personal")
    assert r.headers["Location"].endswith("/")


def test_dashboard_sin_sesion(client):
    assert client.get("/dashboard").status_code == 302


def test_chatbot_sin_sesion(client):
    assert client.post("/chatbot", json={"mensaje": "hola"}).status_code == 401


def test_chatbot_ignora_acentos(client):
    login(client)
    r = client.post("/chatbot", json={"mensaje": "¿En qué aula me toca?"})
    assert "Edificio C" in r.get_json()["respuesta"]


def test_chatbot_busca_numero_control(client):
    login(client)
    r = client.post("/chatbot", json={"mensaje": "26640281"})
    assert "Juan Angel Gutierrez" in r.get_json()["respuesta"]


def test_historial_persiste(client):
    login(client)
    client.post("/chatbot", json={"mensaje": "hola"})
    assert "¡Hola! ¿Cómo estás hoy?" in client.get("/dashboard").get_data(as_text=True)