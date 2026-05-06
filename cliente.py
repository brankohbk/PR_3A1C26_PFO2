"""
cliente.py
----------
Cliente de consola para interactuar con los endpoints de servidor.py.
Permite:
    - Registrar nuevos usuarios
    - Iniciar sesión
    - Acceder a la página de tareas (requiere sesión activa)
"""

import requests
import json
from typing import Optional

BASE_URL = "http://localhost:5000"


class ClienteAPI:
    """Cliente HTTP para interactuar con la API REST de tareas."""

    def __init__(self, base_url: str = BASE_URL):
        """
        Inicializa el cliente con una sesión persistente.
        
        Args:
            base_url: URL base de la API (por defecto: http://localhost:5000)
        """
        self.base_url = base_url
        # requests.Session() mantiene cookies entre solicitudes automáticamente
        self.session = requests.Session()

    def registro(self, usuario: str, contraseña: str) -> dict:
        """
        Registra un nuevo usuario.

        Args:
            usuario: Nombre de usuario
            contraseña: Contraseña

        Returns:
            Diccionario con la respuesta del servidor
        """
        url = f"{self.base_url}/registro"
        payload = {"usuario": usuario, "contraseña": contraseña}

        try:
            response = self.session.post(url, json=payload)
            return {
                "status": response.status_code,
                "data": response.json(),
                "exitoso": response.status_code == 201,
            }
        except requests.exceptions.ConnectionError:
            return {
                "status": 0,
                "data": {"error": f"No se pudo conectar a {self.base_url}"},
                "exitoso": False,
            }
        except Exception as e:
            return {"status": 0, "data": {"error": str(e)}, "exitoso": False}

    def login(self, usuario: str, contraseña: str) -> dict:
        """
        Inicia sesión con las credenciales proporcionadas.

        Args:
            usuario: Nombre de usuario
            contraseña: Contraseña

        Returns:
            Diccionario con la respuesta del servidor
        """
        url = f"{self.base_url}/login"
        payload = {"usuario": usuario, "contraseña": contraseña}

        try:
            response = self.session.post(url, json=payload)
            return {
                "status": response.status_code,
                "data": response.json(),
                "exitoso": response.status_code == 200,
            }
        except requests.exceptions.ConnectionError:
            return {
                "status": 0,
                "data": {"error": f"No se pudo conectar a {self.base_url}"},
                "exitoso": False,
            }
        except Exception as e:
            return {"status": 0, "data": {"error": str(e)}, "exitoso": False}

    def tareas(self) -> dict:
        """
        Obtiene la página HTML de bienvenida (requiere sesión activa).

        Returns:
            Diccionario con la respuesta del servidor
        """
        url = f"{self.base_url}/tareas"

        try:
            response = self.session.get(url)
            if response.status_code == 200:
                return {
                    "status": response.status_code,
                    "data": response.text,
                    "exitoso": True,
                }
            else:
                return {
                    "status": response.status_code,
                    "data": response.json(),
                    "exitoso": False,
                }
        except requests.exceptions.ConnectionError:
            return {
                "status": 0,
                "data": {"error": f"No se pudo conectar a {self.base_url}"},
                "exitoso": False,
            }
        except Exception as e:
            return {"status": 0, "data": {"error": str(e)}, "exitoso": False}

    def mostrar_resultado(self, resultado: dict, accion: str = ""):
        """
        Imprime el resultado de una acción de forma legible.

        Args:
            resultado: Diccionario con status, data y exitoso
            accion: Descripción de la acción realizada
        """
        status_color = "✅" if resultado["exitoso"] else "❌"
        print(f"\n{status_color} [{resultado['status']}] {accion}")

        if isinstance(resultado["data"], str):
            # Para HTML
            print(resultado["data"][:200] + "..." if len(resultado["data"]) > 200 else resultado["data"])
        else:
            # Para JSON
            print(json.dumps(resultado["data"], indent=2, ensure_ascii=False))


def mostrar_menu():
    """Muestra el menú principal de opciones."""
    print("\n" + "=" * 50)
    print("📋 CLIENTE API - SISTEMA DE TAREAS")
    print("=" * 50)
    print("1. 📝 Registrarse")
    print("2. 🔐 Iniciar sesión")
    print("3. 📄 Ver página de tareas")
    print("4. ❌ Salir")
    print("=" * 50)


def main():
    """Función principal: bucle interactivo del cliente."""
    cliente = ClienteAPI()

    print("🚀 Cliente conectando a", BASE_URL)

    while True:
        mostrar_menu()
        opcion = input("\nElige una opción (1-4): ").strip()

        if opcion == "1":
            # Registro
            usuario = input("Nombre de usuario: ").strip()
            contraseña = input("Contraseña: ").strip()

            if not usuario or not contraseña:
                print("❌ El usuario y la contraseña no pueden estar vacíos.")
                continue

            resultado = cliente.registro(usuario, contraseña)
            cliente.mostrar_resultado(resultado, "Registro")

        elif opcion == "2":
            # Login
            usuario = input("Nombre de usuario: ").strip()
            contraseña = input("Contraseña: ").strip()

            if not usuario or not contraseña:
                print("❌ El usuario y la contraseña no pueden estar vacíos.")
                continue

            resultado = cliente.login(usuario, contraseña)
            cliente.mostrar_resultado(resultado, "Login")

        elif opcion == "3":
            # Obtener tareas
            resultado = cliente.tareas()
            cliente.mostrar_resultado(resultado, "Ver página de tareas")

        elif opcion == "4":
            # Salir
            print("\n👋 ¡Hasta luego!")
            break

        else:
            print("❌ Opción no válida. Intenta de nuevo.")


if __name__ == "__main__":
    main()
