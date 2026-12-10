# Demostración reproducible

Trabaja sobre `development` integrado con PostgreSQL 16 de demostración y Python 3.13. Usa una base vacía y aislada. Define `DATABASE_URL` y `DEMO_PASSWORD` para ese entorno. Prepara la variable de contraseña fuera de la pantalla compartida. Configura `DEBUG=True` y `DEMO_MODE=True` solo en esta instancia, además de `ALLOWED_HOSTS=127.0.0.1,localhost` y `EMAIL_BACKEND=django.core.mail.backends.locmem.EmailBackend` en el entorno de demostración.

~~~bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py check
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000
~~~

La semilla crea catálogos, configuración, cuentas, empresas, convocatorias y avisos de demostración. Ejecuta la semilla antes de iniciar la exposición y conserva su información de acceso en el entorno local. El modo demo habilita el acceso directo para los roles que muestra la pantalla de login. Para una cuenta de empresa, usa el usuario sintético creado por la semilla y su contraseña local.

| Recorrido | Acción prevista | Resultado |
| --- | --- | --- |
| Portada | Abre `http://127.0.0.1:8000/`. | Métricas y convocatorias destacadas calculadas con C04 y C12. |
| Talento | Accede al modo egresado, abre su dashboard y selecciona una convocatoria vigente. | Aparecen las oportunidades, motivos y compatibilidad. Guarda una oportunidad y verifica la lista de guardadas. |
| Empresa | Accede a la cuenta de reclutador de demo y abre su dashboard. | Panel de convocatoria, estados y alcance. El editor conserva las reglas de publicación del contexto Convocatorias. |
| Moderación | Accede al modo administrador y abre **Panel de moderación**. Observa una convocatoria pendiente que corresponda a una empresa con reclutador. | Se actualiza su estado y el reclutador recibe el aviso. La prueba de transacción cubre un fallo al escribirlo. |
| DNI existente | Muestra el [reporte Newman](newman-resumen.json). Para repetirlo, importa la colección de Integraciones y ejecuta solo **Validación de DNI existente** con una sesión local sintética. | Cinco solicitudes y diez aserciones. El archivo de entorno temporal conserva las variables de sesión fuera del repositorio. |

Si la red de la sala impide las descargas de imágenes de la semilla, usa los registros que haya preparado la ejecución anterior. Para repetir la prueba de DNI consulta [Postman](../../postman/README.md#ejecutar-el-ejemplo-contra-django).
