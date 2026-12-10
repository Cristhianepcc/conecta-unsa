# Demostración reproducible de la Práctica 08

## Preparación

Usa Python 3.13, PostgreSQL 16, Chrome o Chromium con driver compatible y Node en PATH para Newman. Configura `DATABASE_URL` para una base de demostración aislada y el backend de correo en memoria con `EMAIL_BACKEND=django.core.mail.backends.locmem.EmailBackend`. Para la demostración local usa `DEBUG=True`, `DEMO_MODE=False` y `ALLOWED_HOSTS=localhost,127.0.0.1`. Mantén las claves y los valores de sesión en el entorno local.

Desde la raíz del repositorio con el entorno virtual activado, ejecuta:

```text
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_taxonomia
python manage.py seed_config
python manage.py seed_elegibilidad
python manage.py runserver 127.0.0.1:8000
```

## Recorrido en vivo

1. Abre `http://127.0.0.1:8000/app/` y en Chrome el panel **Network** con filtro `/api/v1/`. Verifica el GET de portada. En una base vacía los contadores empiezan en cero.
2. Registra desde la aplicación una empresa con datos ficticios y un RUC de once dígitos reservado para esta demostración. Inicia sesión con el usuario registrado y comprueba que la empresa pendiente ve un panel limitado. En la base aislada puedes activarla desde Django Admin y volver a iniciar sesión. Crea la cuenta de administración local con `python manage.py createsuperuser` si la necesitas.
3. Con la empresa activa, abre **Publicar convocatoria**. Usa el tipo Empleo, un título y descripción sintéticos, fecha futura, una ubicación, duración, un régimen de prueba, el destino `https://example.invalid/postular`, un correo ficticio y la declaración de no discriminación. Comprueba el `POST /api/v1/convocatorias/` y edita la convocatoria desde el panel. La API determina si queda pendiente o se publica.
4. Abre `http://127.0.0.1:8000/api/v1/swagger/`. Examina la respuesta de portada, el esquema de error y el multipart de empresas. Elige `GET /api/v1/inicio/` para **Try it out** sin introducir tokens.
5. Para un acceso institucional en vivo, configura un cliente Google/allauth autorizado para la instancia y usa una cuenta de prueba de Google Workspace del dominio institucional. La cuenta administrativa requiere la allowlist de Core. Cuando no haya acceso al proveedor, demuestra las rutas de egresado y moderación con Selenium y explica que el inicio se prepara mediante una fixture del resultado de Google que pasa por allauth.

El [README del frontend](../../../../frontend/README.md) describe el montaje alternativo con frontend estático y backend en otro puerto. Durante la pantalla compartida muestra las columnas de estado, método y ruta. Mantén cerradas las cabeceras, cuerpos de autenticación y el almacenamiento de cookies.

## Aceptación y pruebas

Instala Newman 6.2.3 en un directorio temporal mediante `npm install --prefix <directorio-temporal> newman@6.2.3`. Define `NEWMAN_CLI` con la ruta del archivo `node_modules/newman/bin/newman.js` y, si quieres exportarlo, `NEWMAN_RESUMEN` con una ruta de salida fuera del repositorio. Para guardar temporalmente las capturas y trazas de Selenium puedes definir `FRONTEND_EVIDENCIAS`.

```text
python -m pytest conecta_unsa/api/test_postman.py
python -m pytest functional_tests/test_frontend_api.py
python -m pytest conecta_unsa/api/test_esquema.py
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate --check
python -m coverage run -m pytest apps conecta_unsa functional_tests
python -m coverage report --include=apps/*
```

En el primer comando espera ocho colecciones, 70 requests y 140 aserciones. En Selenium se prueban la aplicación publicada por Django y una copia estática con otro puerto. La suite de PostgreSQL crea y limpia su propia base. Para la validación con herramientas del equipo, usa la revisión integrada y las [instrucciones de Jenkins y SonarQube](../validacion-ci.md).
