# Revisar el Bloque 9

1. Cambia a `refactor/frontend-paridad-visual`, activa Python 3.13 y apunta `DATABASE_URL` a PostgreSQL 16 local.
2. Si la base está vacía, aplica `python manage.py migrate` y ejecuta `python manage.py seed_taxonomia`, `python manage.py seed_config` y `python manage.py seed_elegibilidad`. Para alta y edición usa una cuenta ficticia en una base de revisión.
3. Ejecuta `python manage.py runserver 127.0.0.1:8000`. Abre `http://127.0.0.1:8000/` y `http://127.0.0.1:8000/app/`. Para rutas y disponibilidad de los datos consulta la [matriz](matriz.md).
4. Compara a 1360 × 960 y 390 × 844. Para probar el menú móvil, abre una pantalla autenticada, pulsa el botón de menú y vuelve a cerrarlo con Escape o mediante el overlay.
5. Prueba el montaje de dos orígenes con el procedimiento del [README de frontend](../../../../frontend/README.md).

## Repetir las capturas

Configura Chrome/Chromium y su driver. Activa PostgreSQL de pruebas y define `BLOQUE9_CAPTURAS` con una carpeta de destino fuera del repositorio. En PowerShell puede usarse `$env:BLOQUE9_CAPTURAS = "$env:TEMP\conecta-b9-legacy"`. Ejecuta `python -m pytest functional_tests/test_paridad_visual.py`. Para la versión independiente cambia el directorio de salida y define `$env:BLOQUE9_API = "1"` antes de ejecutar el mismo comando. El test comprueba Inter y registra resoluciones, anchuras e iconos.

Las imágenes y el inventario HTTP excluyen cabeceras, cuerpos, cookies, JWT y contraseñas. La fixture prepara el resultado institucional de prueba, que se finaliza con allauth. Un acceso OAuth real requiere la configuración del proveedor en el entorno de revisión.

## Trazas HTTP

| Clase | Rutas observadas y criterio |
| --- | --- |
| REST de negocio | Métodos GET, POST, PUT, PATCH y DELETE de `/api/v1/`, según el flujo. [Contratos](../../../api/contratos-v1.md) |
| Infraestructura | `/frontend/seguridad/`, `/frontend/continuar/` y el flujo existente de Google/allauth. |
| Recursos estáticos | `/app/`, los módulos, PWA y recursos de marca, `/static/` y los CDN fijados. |
| Multimedia | `/media/` y URLs seguras devueltas por REST. La fixture de captura usa identidades y empresas sin archivos privados. |
| Excepciones deliberadas | Navegación informativa, recuperación de contraseña, Django Admin y salida al destino devuelto por CON-04. |
| HTML legacy de negocio | Los recorridos independientes Selenium comprueban que no se usa como fuente de datos ni como destino de formularios. |

[Resultados por escenario BDD de la práctica](../semana-3/newman.json) · [Demostración de las APIs](../semana-3/demo-reproducible-final.md)
