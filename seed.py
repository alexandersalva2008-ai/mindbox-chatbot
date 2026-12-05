import os

from werkzeug.security import generate_password_hash

from app import app
from db import get_db, init_db

USUARIOS = [
    ("juan", "26640281", "Juan Angel Gutierrez", "estudiantes"),
    ("rodrigo", "123", "Rodrigo Flores Rios", "estudiantes"),
    ("RFCDOC01", "RFC-COD01", "Docente 01", "personal"),
    ("RFCDOC02", "RFC-COD02", "Docente 02", "personal"),
    ("aspirante1", "f-260001", "Aspirante 1", "aspirantes"),
    ("aspirante2", "f-260002", "Aspirante 2", "aspirantes"),
    ("admin", "Admin-2026", "Administrador", "admin"),
]

ALUMNOS = [
    ("26640281", "Juan Angel Gutierrez"),
    ("26640286", "Rodrigo Flores Rios"),
    ("26640294", "Manuel Bermudez Zarate"),
    ("26640283", "Andres Barron Aranda"),
]

with app.app_context():
    if os.path.exists(app.config["DATABASE"]):
        os.remove(app.config["DATABASE"])
    init_db()
    db = get_db()
    db.executemany(
        "INSERT INTO usuarios (usuario, password_hash, nombre, rol) VALUES (?, ?, ?, ?)",
        [(u, generate_password_hash(p), n, r) for u, p, n, r in USUARIOS],
    )
    db.executemany(
        "INSERT INTO alumnos (numero_control, nombre) VALUES (?, ?)",
        ALUMNOS,
    )
    db.commit()
    print(f"BD creada con {len(USUARIOS)} usuarios y {len(ALUMNOS)} alumnos.")