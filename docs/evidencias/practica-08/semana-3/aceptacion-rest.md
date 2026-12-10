# Aceptación REST con PostgreSQL

La suite `conecta_unsa/api/test_postman.py` siembra datos sintéticos en la base de pytest, arranca Django por loopback y ejecuta las ocho colecciones versionadas. Los resultados individuales de los 70 escenarios están en [newman.json](newman.json). El reporte guarda códigos HTTP y resultados de las aserciones. Las cookies, contraseñas, JWT y respuestas completas se quedan en archivos temporales fuera del repositorio.

El resultado de Google Workspace se prepara como fixture controlada y pasa por la finalización real de allauth antes de ejecutar el canje mediante HTTP. La prueba comprueba la procedencia y el CSRF de Django. El acceso con Google real requiere configurar las credenciales OAuth en el entorno de demostración.

## Repetir

1. Usa PostgreSQL 16 con sus zonas horarias IANA, Python 3.13 y las dependencias del proyecto. Configura DATABASE_URL para una instancia aislada donde pytest pueda crear su base de pruebas.
2. Instala Newman 6.2.3 en un directorio temporal y define NEWMAN_CLI con la ruta a su archivo node_modules/newman/bin/newman.js. El ejecutable Node debe estar en PATH.
3. Ejecuta `python -m pytest conecta_unsa/api/test_postman.py`. Si necesitas un reporte adicional, define NEWMAN_RESUMEN con una ruta de salida. Sin NEWMAN_CLI, pytest omite esta prueba externa de forma explícita.
4. La variante usada en Windows requirió completar la zona America/Lima ausente del PostgreSQL portátil. Se repitió la colección sin alterar sus condiciones ni aserciones.
