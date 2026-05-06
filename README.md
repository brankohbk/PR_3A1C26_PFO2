# PFO 2 — Sistema de Gestión de Tareas con API REST

API REST construida con **Flask** y **SQLite**. Permite registrar usuarios, iniciar sesión y acceder a una pantalla de bienvenida protegida.

---

## Requisitos

- Python 3.8+
- pip

## Instalación

```bash
pip install flask werkzeug
```

---

## Ejecución

```bash
python servidor.py
```

El servidor quedará disponible en `http://localhost:5000`.

---

## Endpoints

### `POST /registro`

Registra un nuevo usuario con contraseña hasheada.

**Body JSON:**

```json
{ "usuario": "ana", "contraseña": "1234" }
```

**Respuestas:**

| Código  | Descripción                           |
|-------- |-------------                          |
| 201     | Usuario creado correctamente          |
| 400     | Faltan campos o el usuario ya existe  |

---

### `POST /login`

Verifica credenciales e inicia una sesión.

**Body JSON:**

```json
{ "usuario": "ana", "contraseña": "1234" }
```

**Respuestas:**

| Código  | Descripción                 |
|-------- |-------------                |
| 200     | Login exitoso               |
| 401     | Credenciales incorrectas    |
| 400     | Faltan campos               |

---

### `GET /tareas`

Devuelve una página HTML de bienvenida. Requiere sesión activa.

**Respuestas:**

| Código  | Descripción                                |
|-------- |-------------                               |
| 200     | HTML con el nombre del usuario logueado    |
| 401     | Sin sesión activa                          |

---

## Pruebas con curl

```bash
# 1. Registrar usuario
curl -X POST http://localhost:5000/registro \
     -H "Content-Type: application/json" \
     -d '{"usuario": "ana", "contraseña": "1234"}'

# 2. Login (guarda la cookie de sesión en cookie.txt)
curl -X POST http://localhost:5000/login \
     -H "Content-Type: application/json" \
     -d '{"usuario": "ana", "contraseña": "1234"}' \
     -c cookie.txt

# 3. Acceder a /tareas con la sesión activa
curl http://localhost:5000/tareas -b cookie.txt
```

## Pruebas con Postman / Thunder Client

1. `POST /registro` → body raw JSON con usuario y contraseña
2. `POST /login` → mismo body; habilitar "Save cookies"
3. `GET /tareas` → sin body; la cookie de sesión se envía automáticamente

---

## Estructura del proyecto

```
pfo2/
├── servidor.py   # API Flask + SQLite
├── README.md     # Este archivo
└── tareas.db     # Base de datos (se crea automáticamente al ejecutar)
```

---

## Evidencia de tests

### 1- Sin iniciar sesión

![Test1](docs/01%20-%20Unauthorized.png)

### 2- Registro exitoso

![Test2](docs/02%20-%20Registro%20exitoso.png)

### 3- Error al tratar de registrar el mismo usuario

![Test3](docs/03%20-%20Registro%20duplicado.png)

### 4- Error de contraseña incorrecta

![Test4](docs/04%20-%20Contraseña%20incorrecta.png)

### 5- Inicio de sesión exitoso

![Test5](docs/05%20-%20Login%20exitoso.png)

### 6- Login exitoso, mensaje de bienvenida

![Test5](docs/06%20-%20Homepage.png)

---

## Preguntas conceptuales

### ¿Por qué hashear contraseñas?

Guardar contraseñas en texto plano implica que cualquier persona con acceso a la base de datos (por una brecha, un backup mal protegido o un error de configuración) obtiene las contraseñas reales de todos los usuarios. El hash es una función unidireccional: permite verificar si una contraseña ingresada es correcta sin necesidad de almacenarla. Se usa `werkzeug.security.generate_password_hash` que aplica **pbkdf2:sha256** con un salt aleatorio, por lo que dos usuarios con la misma contraseña producen hashes diferentes.

### Ventajas de usar SQLite en este proyecto

SQLite no requiere instalar ni configurar un servidor de base de datos separado: todo queda en un único archivo `.db`. Para un proyecto académico o de desarrollo esto simplifica enormemente el setup, no hay credenciales de conexión extra que gestionar y el archivo puede copiarse o versionarse directamente. La librería `sqlite3` ya viene incluida en Python, así que no se necesita ninguna dependencia adicional para la capa de persistencia.
