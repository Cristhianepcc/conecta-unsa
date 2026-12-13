# Revisar el Bloque 10

Usa la rama `refactor/frontend-paridad-visual`, el entorno Python del proyecto y una base PostgreSQL de revisión. Aplica las migraciones antes de iniciar Django. La migración `usuarios.0007` registra la fecha de cotejo de nuevas identidades verificadas. Si la base está vacía, carga taxonomía, configuración y elegibilidad con sus comandos habituales.

```powershell
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Abre `http://127.0.0.1:8000/` para revisar Django y `http://127.0.0.1:8000/app/` para el frontend REST. Para probar un servidor estático en otro origen, usa los pasos del [README del frontend](../../../../frontend/README.md).

En el panel de empresa, abre una convocatoria observada. Comprueba el comentario y los valores de contacto y postulación. Modifica vacantes y beneficios y observa el cambio de la transparencia antes de enviar. En el panel de egresado, abre guardadas e historial y comprueba una convocatoria caducada. En moderación, revisa la razón social y el detalle de una coincidencia.

## Reproducir las evidencias

Configura Chrome o Chromium y su driver. Con PostgreSQL de pruebas activo, ejecuta las siguientes variantes desde la raíz.

```powershell
$env:BLOQUE9_CAPTURAS = Join-Path $env:TEMP 'conecta-b10-original'
Remove-Item Env:BLOQUE9_API -ErrorAction SilentlyContinue
python -m pytest functional_tests/test_paridad_visual.py

$env:BLOQUE9_CAPTURAS = Join-Path $env:TEMP 'conecta-b10-rest'
$env:BLOQUE9_API = '1'
python -m pytest functional_tests/test_paridad_visual.py
```

Las variables conservan sus nombres anteriores para compatibilidad. Las pruebas crean sus propias cuentas, sesiones y convocatorias. Para ejecutar Newman con la suite, define `NEWMAN_CLI` con la ruta local a `newman.js`. Para repetir el canje de Google con credenciales institucionales, configura el proveedor en el entorno local.
