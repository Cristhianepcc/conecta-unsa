"""Comprueba las rutas servidas por el Django del contenedor local."""

import sys
from urllib.request import urlopen


def main():
    for path in sys.argv[1:]:
        with urlopen("http://127.0.0.1:8000" + path, timeout=3) as response:
            if response.status != 200:
                raise RuntimeError(f"{path} devolvió HTTP {response.status}")
            if path == "/" and b'id="aplicacion"' not in response.read():
                raise RuntimeError("La raíz no entrega el shell del frontend.")
            if path == "/app.js" and response.headers.get_content_type() != "application/javascript":
                raise RuntimeError("El módulo principal del frontend no se sirve como JavaScript.")
            print(f"HTTP 200 {path}")


if __name__ == "__main__":
    main()
