import os
import tempfile

os.environ.setdefault("SECRET_KEY", "test")

import pytest
from werkzeug.security import generate_password_hash

from app import app as flask_app
from db import get_db, init_db


@pytest.fixture
def app():
    fd, ruta = tempfile.mkstemp()
    os.close(fd)
    flask_app.config.update(TESTING=True, DATABASE=ruta, SECRET_KEY="test")

    with flask_app.app_context():
        init_db()
        db = get_db()
        db.execute(
            "INSERT INTO usuarios (usuario, password_hash, nombre, rol) VALUES (?, ?, ?, ?)",
            ("juan", generate_password_hash("26640281"), "Juan", "estudiantes"),
        )
        db.execute(
            "INSERT INTO alumnos (numero_control, nombre) VALUES (?, ?)",
            ("26640281", "Juan Angel Gutierrez"),
        )
        db.commit()

    yield flask_app
    os.unlink(ruta)


@pytest.fixture
def client(app):
    return app.test_client()