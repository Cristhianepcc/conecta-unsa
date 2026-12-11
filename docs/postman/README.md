# Pruebas de aceptación BDD en Postman

**CONECTA UNSA · Práctica 08 · Issue #35**

Responsables asignados: **JPostigo48** (especificaciones Gherkin) y **Cristhianepcc** (colecciones, entorno, scripts y evidencias).

Cada colección representa un módulo, cada carpeta una `Feature` y cada request un `Scenario`. El nombre y el identificador entre corchetes coinciden con el escenario en [Gherkin](../bdd/). Los [contratos REST](../api/contratos-v1.md) definen las respuestas esperadas.

## Importar las colecciones y el entorno

1. Abre Postman y selecciona **Import**. Añade los ocho archivos `*.postman_collection.json` de este directorio. Aparecerán bajo **Collections**.
2. Vuelve a **Import** y selecciona [desarrollo-local.postman_environment.json](desarrollo-local.postman_environment.json). En el selector de entornos elige **CONECTA UNSA · Desarrollo local**.
3. En **Environments**, abre el entorno y comprueba el valor local de `base_url`. El valor inicial es `http://127.0.0.1:8000`. Usa el mismo host y puerto en el navegador y en Postman, sin barra final.
4. Completa las variables de sesión, credenciales e identificadores de prueba solo en los valores locales de Postman. El archivo compartido deja esas variables vacías. Los scripts de pre-request indican cuáles necesita cada escenario.

Consulta la [guía de importación de Postman](https://learning.postman.com/docs/getting-started/importing-and-exporting/importing-data/).

## Ejecutar el ejemplo contra Django

1. Prepara un entorno local con una base de datos de desarrollo y las dependencias del proyecto. Consulta [EMPEZAR-AQUI.md](../../EMPEZAR-AQUI.md) y [.env.example](../../.env.example). Para una base de pruebas nueva, ejecuta desde la raíz del repositorio:

   ```powershell
   python manage.py migrate
   python manage.py seed_taxonomia
   python manage.py runserver 127.0.0.1:8000
   ```

2. Con `DEBUG=True` y `DEMO_MODE=True` en el entorno local, abre `http://127.0.0.1:8000/usuarios/login/` en el navegador e inicia una sesión de prueba con la opción demo de egresado. También puedes iniciar sesión con una cuenta local de prueba existente.
3. En las herramientas de desarrollo del navegador, abre **Application** o **Storage** › **Cookies** › `http://127.0.0.1:8000` y copia el valor de `sessionid`. Pégalo únicamente como valor local de `django_session_id` en Postman. Los requests autenticados de esta carpeta lo usan en la cabecera `Cookie`. El caso anónimo desactiva el envío automático de cookies y no incorpora esa cabecera.
4. Abre **Integraciones** › **Validación de DNI existente** › **[INT-LEG] Rechazar un DNI con formato inválido**. Comprueba que **Params** muestre `dni={{dni_invalido}}` y que el entorno tenga `dni_invalido=abc`.
5. Pulsa **Send**. Debe aparecer **400 Bad Request** con este JSON:

   ```json
   {
     "estado": "formato_invalido",
     "mensaje": "El DNI debe tener 8 dígitos."
   }
   ```

   Abre **Test Results** para ver las dos aserciones aprobadas. El código `400` es el resultado esperado de esta prueba de validación.

Si el ejemplo devuelve `302`, renueva la sesión del navegador y actualiza la variable local. En el escenario anónimo, `302` es el resultado esperado y se prueba la cabecera `Location`. El seguimiento automático de redirecciones está desactivado. Si el request no se envía y el script indica una variable vacía, revisa el entorno seleccionado.

Puedes ejecutar toda la carpeta en Postman con **Run folder**. Antes de hacerlo, configura también `dni_validado` con un DNI sintético que exista en el padrón local de prueba y cuya carrera esté activa. `dni_no_encontrado` ya apunta a un valor ausente del padrón demo actual. Para usar Newman, prepara una copia **temporal** del JSON del entorno con los valores de prueba disponibles para el runner, guárdala fuera del repositorio y elimínala después de ejecutar:

```powershell
newman run docs/postman/integraciones.postman_collection.json -e 'C:\ruta\temporal\conecta-local.postman_environment.json' --folder 'Validación de DNI existente'
```

## Preparar los escenarios v1

La ruta de DNI existente usa la sesión descrita arriba. Las rutas `/api/v1/` ya se verificaron con Newman contra Django y PostgreSQL 16. La prueba prepara los datos y restaura sus precondiciones. [Instrucciones para repetir](../evidencias/practica-08/semana-3/aceptacion-rest.md)

| Variables | Cómo preparar los datos para v1 |
| --- | --- |
| `token_egresado`, `token_reclutador`, `token_admin` | JWT de acceso de cuentas locales sintéticas con los roles correspondientes. Para el administrador, registra su cuenta de prueba en la allowlist. |
| `token_reclutador_pendiente`, `token_reclutador_verificado` | Reclutador de empresa pendiente y reclutador de empresa activa verificada con datos limpios para comprobar publicación automática. |
| `token_perfil_nuevo`, `token_perfil_incompleto` | JWT de dos egresados distintos que aún no completaron el perfil. |
| `reclutador_usuario`, `reclutador_password`, `refresh_renovacion`, `refresh_rotado`, `refresh_cierre` | Credenciales de prueba para AUTH-01, un refresh fresco para renovar, otro ya rotado para el caso de rechazo y otro válido para cerrar sesión. |
| `django_institucional_session_id`, `django_institucional_csrf` | Cookie de sesión y cookie CSRF de la misma sesión creada por Google/allauth para una cuenta de prueba. AUTH-02 envía el valor CSRF también en `X-CSRFToken`. El caso negativo lo omite a propósito. |
| `ruc_nuevo`, `reclutador_nuevo`, `password_registro`, `empresa_propia_id` | RUC sintético de once dígitos y username sin uso, contraseña de prueba de al menos ocho caracteres e ID de la empresa vinculada al reclutador de pruebas. |
| `carrera_*_id`, `credencial_*_id`, `credencial_*_slug` | Registros de taxonomía y credenciales con los estados y la propiedad del `Given`. El perfil público de prueba necesita un único detalle visible igual a `Taller público de prueba` y al menos otro oculto. |
| `conv_*_id`, `conv_destino`, `conv_pendiente_busqueda`, `fecha_limite` | IDs de las convocatorias preparadas conforme al `Given`, URL del medio externo, texto del título para la búsqueda del panel y fecha futura `YYYY-MM-DD` para los envíos. Confirma que `id_inexistente` siga ausente de la base de pruebas. |
| `not_*_id` | IDs de notificaciones de las cuentas sintéticas, con el tipo, estado de lectura y propiedad de cada `Given`. |
| `dni_validado`, `dni_no_encontrado`, `dni_invalido` | Valores sintéticos para una coincidencia en padrón, un valor ausente y un formato inválido, respectivamente. |

El **GIVEN** está en la descripción, parámetros, cabeceras, autenticación y **Scripts › Pre-request**. En los cuerpos dinámicos, el script genera el JSON de `{{cuerpo_bdd}}` a partir de los valores locales. La plantilla visible figura en la descripción del request. El **WHEN** es el método y la URL del request. El **THEN** está en **Scripts › Post-response**, con `pm.test()` y `pm.expect()`.

Ejecuta los escenarios sobre una base de pruebas. Restaura el estado del `Given` antes de repetir escenarios que cambian datos (p. ej. registrar una empresa, rotar un token, completar el perfil y moderar una convocatoria). Un `401`, `403` o `404` de v1 solo tiene valor como prueba si el controlador implementado devuelve también el código de error y el JSON del contrato.

## Capturas para la entrega

1. **Estructura de colecciones**. En **Collections**, deja visibles los ocho módulos. Expande **Integraciones** › **Validación de DNI existente** para mostrar sus requests. Expande también una carpeta de **Convocatorias** si hay espacio. La captura debe mostrar los tres niveles: colección, carpeta y request.
2. **Request con script BDD**. Abre **[INT-LEG] Rechazar un DNI con formato inválido**, envíalo y selecciona **Scripts › Post-response**. Deja visibles el método `GET`, la ruta, los comentarios `// GIVEN`, `// WHEN`, `// THEN` y las líneas con `pm.test()` y `pm.expect()`. Mantén visible **400 Bad Request** y, si cabe, **Test Results** con ambas pruebas aprobadas.

Oculta el editor del entorno y las cabeceras con cookies o tokens antes de capturar. Las dos capturas están pendientes de obtener desde la interfaz de Postman.

## Resultado de las verificaciones

| Alcance | Resultado |
| --- | --- |
| 8 colecciones, 13 carpetas, 70 requests y un entorno | JSON de colecciones validado con el esquema oficial v2.1, lectura mediante el SDK de Postman, sintaxis JavaScript de los 140 scripts, parseo de los 13 archivos Gherkin y correspondencia 1:1 de módulos, features, escenarios, solicitudes y estados HTTP. Se comprobó que el cuerpo JSON conserva comillas y barras y que Newman omite el envío cuando falta una variable necesaria. |
| **Existente** · `/api/validar-dni/` | Newman ejecutó **5 requests, 10 aserciones aprobadas y 0 fallidas** contra Django 6.0.6 local, con SQLite temporal, sesión y padrón sintéticos. Respuestas observadas: `400` por formato, `302` sin sesión, `200` sin coincidencia, `200` con coincidencia y `405` para HEAD autenticado. |
| **Existente** · Pruebas de Django | **7 pruebas aprobadas** de `apps.integraciones` en el mismo entorno aislado. |
| **Implementada** · `/api/v1/` | **65 escenarios aprobados** contra Django y PostgreSQL 16. Con los cinco escenarios de compatibilidad se verificaron 70 requests y 140 aserciones. [Resultados por escenario](../evidencias/practica-08/semana-3/newman.json) |
| **Bloque 10** · Paridad REST | **78 requests y 156 aserciones aprobadas** en PostgreSQL, incluidos los cinco casos de compatibilidad. El parser validó las 13 features. El esquema v2.1 y el SDK validaron las ocho colecciones. [Resultados por escenario](../evidencias/practica-08/bloque-10/newman.json) |

[Esquema Postman v2.1](https://schema.postman.com/json/collection/v2.1.0/docs/index.html) · [Aserciones Postman](https://learning.postman.com/docs/tests-and-scripts/write-scripts/postman-sandbox-reference/pm-test-expect/) · [Referencia Gherkin](https://cucumber.io/docs/gherkin/reference/)
