# CONECTA UNSA · Informe final de la Práctica 08

Los bloques 7 y 8 incorporan 33 operaciones REST v1, JWT, OpenAPI y una aplicación frontend separada. La auditoría ejecutó 231 pruebas y cinco subpruebas en PostgreSQL 16.16. Newman verificó 70 escenarios y 140 aserciones. La validación pendiente del equipo comprende CI, Quality Gate, ratificación del Context Map y las dos capturas de Postman.

## Cumplimiento

| Requisito | Entrega y verificación |
| --- | --- |
| T7.1–T7.2 · Infraestructura y JWT | DRF 3.17.2, Simple JWT 5.5.1 y PyJWT 2.12.1 en Python 3.13/Django 6.0.6. Validación de cuenta, vínculo, allowlist, propiedad y roles en el servidor. Pruebas de CSRF y procedencia institucional, vencimiento, revocación, cierre idempotente y reutilización concurrente. [Autenticación](../../../api/autenticacion-v1.md) |
| T7.3–T7.4 · Operaciones y permisos | 33 de 33 operaciones. Se comprobó el contrato JSON, métodos no permitidos, idempotencia, multipart, restricciones de propiedad, privacidad y atomicidad. INT-LEG conserva su contrato con sesión Django. [Matriz de operaciones](operaciones-rest.md) · [Contratos](../../../api/contratos-v1.md) |
| T7.5 · BDD | 65 escenarios de REST v1 y cinco legacy, en ocho colecciones. Newman hizo HTTP contra Django y PostgreSQL con datos sintéticos. El intercambio institucional usa el resultado de Google preparado como fixture y la finalización real de allauth. La ejecución con una cuenta real requiere el acceso OAuth del equipo. [Reproducción](aceptacion-rest.md) · [Resultado individual](newman.json) |
| T8.1 · OpenAPI | Generación y validación de OpenAPI 3.0.3, igualdad con el YAML versionado y contraste con contratos, Postman y rutas Django. Swagger UI y Swagger Editor mostraron las 33 operaciones. El Editor no devolvió diagnósticos. [YAML](../../../openapi.yaml) · [Validación y capturas](openapi.md) |
| T8.2–T8.5 · Frontend | Portada, autenticación, alta de perfil, preferencias, credenciales, registro y panel de empresa, publicación y corrección, detalle, guardadas, historial, feed, notificaciones, comunicados y moderación. La copia independiente completó el canje institucional desde otro puerto. Permanecen disponibles las rutas web de transición, Google/allauth, recuperación e información institucional y Django Admin. [Montaje](../../../../frontend/README.md) · [Diagramas](diagramas.md) |
| T8.6 · Selenium | Seis recorridos nuevos en Chrome y tres pruebas Selenium de regresión. Se verificaron modificaciones persistidas y peticiones de negocio por REST, flujos empresariales, preferencia, credencial pública, guardado, notificaciones, observación atómica y aprobación en lote. La prueba de sesión verificó renovación y revocación. [Pruebas](../../../../functional_tests/test_frontend_api.py) · [Trazas saneadas](http-frontend.json) |
| C01–C16 y migraciones | Fronteras y contratos comprobados por la suite. Ensayos de avance, reversión y reaplicación de las tres migraciones históricas en bases aisladas. Las migraciones de la lista de revocación provienen de Simple JWT. `check` sin incidencias, sin cambios pendientes de modelos y `migrate --check` satisfactorio. [Contratos internos](../../../architecture/contratos-internos.md) · [Auditoría anterior](../auditoria.md) |
| Jenkins y SonarQube | Sin instalaciones accesibles en el entorno auditado. Jenkins ya incluye las suites pytest y Selenium. Newman se ejecutó localmente con la misma aplicación. La futura corrida del equipo necesita Node/Newman para habilitar el caso optativo por `NEWMAN_CLI`. El Quality Gate requiere un resultado real de SonarQube. [Procedimiento del equipo](../validacion-ci.md) |

Las API conservan el backend monolítico modular, sus siete contextos y el adaptador anticorrupción de padrón. Los tokens del frontend residen en memoria de la pestaña. La recarga de la aplicación exige iniciar sesión otra vez como empresa o volver a canjear la sesión institucional vigente. Los workers de PWA guardan solo recursos públicos.

## Resultados comparables

| Medida | Semana 2 | Semana 3 |
| --- | ---: | ---: |
| Pruebas pytest | 195 | 231 |
| Cobertura de `apps/*` con la configuración existente | 84 % | 86 % |
| Requests Newman aprobados | 5 | 70 |
| Aserciones Newman aprobadas | 10 | 140 |

Se aprobaron cinco subpruebas en la semana 3. La cobertura conjunta de `apps/*` y `conecta_unsa/*` fue 85 %. Coverage mide Python y excluye las rutas configuradas en `.coveragerc`. JavaScript se verificó mediante Selenium y comprobación sintáctica. La ejecución dejó advertencias por la carpeta `staticfiles` ausente en la estación de pruebas y por una API de Selenium deprecada. [Línea base](../validacion-y-trazabilidad.md) · [Reporte de ejecución](resultados.json)

## Capturas

- [Portada](capturas/frontend-portada.png)
- [Feed de oportunidades](capturas/frontend-feed.png)
- [Panel de empresa](capturas/frontend-empresa.png)
- [Bandeja de moderación](capturas/frontend-moderacion.png)
- [Swagger UI](capturas/swagger-ui.png) y [Swagger Editor](capturas/swagger-editor.png)

Las capturas de la aplicación provienen del recorrido Selenium con datos sintéticos. Las trazas incluyen el método y la ruta de las peticiones v1.

## Responsabilidades y estado de issues

| Cuenta | Responsabilidades originales | Propuesta frontend de semana 3 |
| --- | --- | --- |
| chriistmas | #26 y #27 | Portada y administración |
| Fllosam | #30 y #36 | Autenticación, usuarios y perfiles |
| luissfernando | #28 y #29 | Convocatorias |
| rcenaov | #25 | Empresas y reclutadores |
| JPostigo48 | #31, #34, #35 y #36 | Notificaciones y cliente API |
| Cristhianepcc | #32, #33 y #35 | Matching y recomendaciones |

La implementación REST y JWT estuvo asignada a JPostigo48. OpenAPI corresponde a JPostigo48 y Fllosam, y BDD y Postman a JPostigo48 y Cristhianepcc. Los commits conservan su autoría Git individual. El cuadro registra asignaciones originales y una distribución propuesta para el frontend.

- **#25–#32** abiertos por los criterios de Jenkins y los pendientes particulares de cada issue. [Auditoría por issue](../validacion-y-trazabilidad.md)
- **#33** abierto hasta que el equipo ratifique el Context Map. [Issue #33](https://github.com/Cristhianepcc/conecta-unsa/issues/33)
- **#34** cerrado con la implementación REST y la aceptación completa. [Issue #34](https://github.com/Cristhianepcc/conecta-unsa/issues/34)
- **#35** abierto hasta cotejar las dos capturas de la interfaz Postman. Está comprobada la ejecución de las ocho colecciones y del reporte de Newman. [Issue #35](https://github.com/Cristhianepcc/conecta-unsa/issues/35) · [Capturas solicitadas](../../../postman/README.md#capturas-para-la-entrega)
- **#36, #57 y #58** verificados y listos para cierre con la publicación de este informe, las capturas y las trazas. [OpenAPI](https://github.com/Cristhianepcc/conecta-unsa/issues/36) · [Frontend](https://github.com/Cristhianepcc/conecta-unsa/issues/57) · [Selenium](https://github.com/Cristhianepcc/conecta-unsa/issues/58)

GitHub Projects requiere permisos adicionales. El tablero conserva sus estados. Los PR se integran con merge commits sobre `development`, conservando las ramas y la autoría.

[Guion](guion-presentacion-final.md) · [Demostración reproducible](demo-reproducible-final.md) · [Ramas, commits y PR](integraciones.md)
