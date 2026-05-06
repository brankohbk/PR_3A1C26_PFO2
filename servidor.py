"""
servidor.py
-----------
API REST con Flask y SQLite para el sistema de gestión de tareas.
Endpoints:
    POST /registro  → crea un usuario con contraseña hasheada
    POST /login     → verifica credenciales
    GET  /tareas    → página HTML de bienvenida (requiere login previo)
"""

from flask import Flask, request, jsonify, session, render_template_string
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os

app = Flask(__name__)

# Clave secreta para firmar la cookie de sesión
# En producción usar una variable de entorno, nunca hardcodear
app.secret_key = os.environ.get("SECRET_KEY", "clave-secreta-desarrollo")

# ─────────────────────────────────────────────
# CONFIGURACIÓN DE BASE DE DATOS
# ─────────────────────────────────────────────
DB_PATH = "tareas.db"


def get_db():
    """Abre una conexión a SQLite y la retorna."""
    conn = sqlite3.connect(DB_PATH)
    # Permite acceder a las columnas por nombre además de por índice
    conn.row_factory = sqlite3.Row
    return conn


def inicializar_db():
    """
    Crea las tablas 'usuarios' y 'tareas' si no existen.
    Se llama una sola vez al iniciar el servidor.
    """
    conn = get_db()
    cursor = conn.cursor()

    # Tabla de usuarios: contraseña almacenada siempre hasheada
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario    TEXT    NOT NULL UNIQUE,
            password   TEXT    NOT NULL
        )
    """)

    # Tabla de tareas: cada tarea pertenece a un usuario
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tareas (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo      TEXT    NOT NULL,
            descripcion TEXT,
            completada  INTEGER NOT NULL DEFAULT 0,
            usuario_id  INTEGER NOT NULL,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        )
    """)

    conn.commit()
    conn.close()
    print("[DB] Base de datos lista.")


# ─────────────────────────────────────────────
# ENDPOINT: POST /registro
# ─────────────────────────────────────────────

@app.route("/registro", methods=["POST"])
def registro():
    """
    Registra un nuevo usuario.

    Body JSON esperado:
        { "usuario": "nombre", "contraseña": "1234" }

    Respuestas:
        201 – usuario creado correctamente
        400 – faltan campos o el usuario ya existe
    """
    data = request.get_json()

    # Validar que llegaron los campos requeridos
    if not data or "usuario" not in data or "contraseña" not in data:
        return jsonify({"error": "Se requieren los campos 'usuario' y 'contraseña'."}), 400

    nombre = data["usuario"].strip()
    contrasena = data["contraseña"]

    if not nombre or not contrasena:
        return jsonify({"error": "El usuario y la contraseña no pueden estar vacíos."}), 400

    # Hashear la contraseña antes de guardarla — nunca en texto plano
    # generate_password_hash usa pbkdf2:sha256 con salt aleatorio por defecto
    password_hash = generate_password_hash(contrasena)

    try:
        conn = get_db()
        conn.execute(
            "INSERT INTO usuarios (usuario, password) VALUES (?, ?)",
            (nombre, password_hash)
        )
        conn.commit()
        conn.close()
        return jsonify({"mensaje": f"Usuario '{nombre}' registrado correctamente."}), 201

    except sqlite3.IntegrityError:
        # UNIQUE constraint falló: el nombre de usuario ya existe
        return jsonify({"error": f"El usuario '{nombre}' ya existe."}), 400


# ─────────────────────────────────────────────
# ENDPOINT: POST /login
# ─────────────────────────────────────────────

@app.route("/login", methods=["POST"])
def login():
    """
    Verifica las credenciales del usuario e inicia sesión.

    Body JSON esperado:
        { "usuario": "nombre", "contraseña": "1234" }

    Respuestas:
        200 – login exitoso, sesión iniciada
        401 – credenciales inválidas
        400 – faltan campos
    """
    data = request.get_json()

    if not data or "usuario" not in data or "contraseña" not in data:
        return jsonify({"error": "Se requieren los campos 'usuario' y 'contraseña'."}), 400

    nombre = data["usuario"].strip()
    contrasena = data["contraseña"]

    conn = get_db()
    fila = conn.execute(
        "SELECT id, password FROM usuarios WHERE usuario = ?", (nombre,)
    ).fetchone()
    conn.close()

    # check_password_hash compara la contraseña ingresada contra el hash guardado
    if fila is None or not check_password_hash(fila["password"], contrasena):
        return jsonify({"error": "Usuario o contraseña incorrectos."}), 401

    # Guarda el id y nombre del usuario en la sesión firmada por Flask
    session["usuario_id"] = fila["id"]
    session["usuario"] = nombre

    return jsonify({"mensaje": f"Bienvenido, {nombre}. Sesión iniciada."}), 200


# ─────────────────────────────────────────────
# ENDPOINT: GET /tareas
# ─────────────────────────────────────────────

PLANTILLA_TAREAS = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mis Tareas</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Segoe UI', Arial, sans-serif;
            background: #f0f4f8;
            display: flex;
            justify-content: center;
            align-items: flex-start;
            min-height: 100vh;
            padding: 40px 20px;
        }
        .container {
            background: white;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.1);
            padding: 40px;
            max-width: 640px;
            width: 100%;
        }
        h1 { color: #2d3748; font-size: 1.8rem; margin-bottom: 8px; }
        .subtitle { color: #718096; margin-bottom: 32px; }
        .badge {
            display: inline-block;
            background: #ebf8ff;
            color: #2b6cb0;
            border-radius: 20px;
            padding: 4px 14px;
            font-size: 0.85rem;
            font-weight: 600;
            margin-bottom: 28px;
        }
        .endpoint-list { list-style: none; }
        .endpoint-list li {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 14px 0;
            border-bottom: 1px solid #e2e8f0;
            font-size: 0.95rem;
            color: #4a5568;
        }
        .endpoint-list li:last-child { border-bottom: none; }
        .method {
            font-family: monospace;
            font-weight: 700;
            font-size: 0.8rem;
            padding: 3px 8px;
            border-radius: 4px;
            min-width: 48px;
            text-align: center;
        }
        .post { background: #fef3c7; color: #92400e; }
        .get  { background: #d1fae5; color: #065f46; }
        .path { font-family: monospace; color: #2d3748; }
        .footer { margin-top: 28px; font-size: 0.82rem; color: #a0aec0; text-align: center; }
    </style>
</head>
<body>
    <div class="container">
        <h1>👋 ¡Bienvenido, {{ usuario }}!</h1>
        <p class="subtitle">Sistema de gestión de tareas — API REST</p>
        <span class="badge">✅ Sesión activa</span>
        <ul class="endpoint-list">
            <li>
                <span class="method post">POST</span>
                <span class="path">/registro</span>
                <span>Registrar un nuevo usuario</span>
            </li>
            <li>
                <span class="method post">POST</span>
                <span class="path">/login</span>
                <span>Iniciar sesión</span>
            </li>
            <li>
                <span class="method get">GET</span>
                <span class="path">/tareas</span>
                <span>Ver esta pantalla de bienvenida</span>
            </li>
        </ul>
        <p class="footer">PFO 2 · Flask + SQLite · werkzeug.security</p>
    </div>
</body>
</html>
"""


@app.route("/tareas", methods=["GET"])
def tareas():
    """
    Muestra la página HTML de bienvenida.
    Requiere que el usuario haya iniciado sesión previamente con POST /login.

    Respuestas:
        200 – HTML de bienvenida con el nombre del usuario
        401 – no hay sesión activa
    """
    # Verifica que exista una sesión activa antes de mostrar el contenido
    if "usuario" not in session:
        return jsonify({"error": "No autorizado. Iniciá sesión en POST /login primero."}), 401

    return render_template_string(PLANTILLA_TAREAS, usuario=session["usuario"])


# ─────────────────────────────────────────────
# PUNTO DE ENTRADA
# ─────────────────────────────────────────────

if __name__ == "__main__":
    inicializar_db()
    # debug=True activa el reloader y mensajes de error detallados
    # En producción usar debug=False y un servidor WSGI como gunicorn
    app.run(host="localhost", port=5000, debug=True)
