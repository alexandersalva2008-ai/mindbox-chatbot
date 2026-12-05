\# MindBox — Login por roles y chatbot de consultas escolares
**Demo en vivo:** https://mindbox-chatbot.onrender.com



Maqueta funcional de un portal escolar para el ITLP: autenticación por rol

(estudiante, personal, aspirante, admin), dashboard protegido y un chatbot

determinista que responde consultas fijas de horario, aula, lista de alumnos y

búsqueda por número de control.



\*\*Qué es:\*\* un ejercicio de backend con Flask para practicar sesiones, rutas

protegidas, contraseñas hasheadas, persistencia en SQLite y escape de salida en

el DOM.



\*\*Qué NO es:\*\* no usa IA ni API de lenguaje. Las respuestas son coincidencia

contra una lista de sinónimos. No es producción.



\## Stack

Python 3.11 · Flask · SQLite · HTML/CSS/JS sin frameworks.



\## Cómo correrlo

```bash

python -m venv venv

source venv/bin/activate        # Windows: venv\\Scripts\\activate

pip install -r requirements.txt

cp .env.example .env            # pon una SECRET\_KEY propia

python seed.py                  # crea la BD y los usuarios de prueba

python app.py                   # http://localhost:5000

