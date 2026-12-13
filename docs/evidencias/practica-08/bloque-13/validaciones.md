# Validación del frontend único

Las verificaciones nativas usaron PostgreSQL 16.16 en un clúster temporal y datos sintéticos. Los resultados del entorno anterior con Docker en Windows se conservan en su [registro original](../bloque-11/README.md).

| Área | Evidencia |
| --- | --- |
| Suite integral | **203 pruebas y 81 subpruebas aprobadas** en 271,48 s. Se registraron 79 advertencias por `staticfiles/` ausente en el entorno nativo y la interfaz obsoleta de Selenium. [Resumen](resultados.json) |
| Navegador | 12 pruebas con Chromium y datos sintéticos. Se recorrieron perfil, registro, convocatoria, moderación, avisos, demo y menú móvil. Se verificaron el montaje de la PWA en la raíz, la ausencia de API y medios en su caché y el funcionamiento desde otro puerto con el puente institucional. |
| Disponibilidad | Migraciones y semillas ejecutadas en PostgreSQL temporal. Django pasó `check` y `makemigrations --check --dry-run`. El arranque nativo devolvió HTTP 200 para `/`, `/app.js`, portada REST, OpenAPI, Swagger UI y la entrada de Django Admin. Se autenticaron las dos cuentas sembradas mediante AUTH-05. |
| Contrato | Esquema regenerado y validado mediante drf-spectacular. Se verifican las 36 operaciones contra las rutas Django, el contrato publicado y Postman. |
| Aceptación | 12 features Gherkin y ocho colecciones. Newman aprobó **76 solicitudes y 152 aserciones** sobre PostgreSQL temporal con el lockfile del proyecto. [Resultados por escenario](newman.json) |
| Puertas de desarrollo | Funcionó `.\dev.ps1 help`. GNU Make en modo de simulación resolvió `dev`, `validate`, `test-newman` y `restart`. La disponibilidad se comprobó con el script HTTP vigente. |
| Diagramas | Los cinco SVG se renderizaron en fondos claro y oscuro. Se actualizaron arquitectura y capas de Convocatorias. |

## Regresión visual

Las 19 pantallas conservan la fixture de referencia, con capturas de 1360 × 960 y 390 × 844. La comparación cuenta píxeles cuya diferencia supera 20 niveles de color en algún canal. En el navegador se verificaron la fuente Inter, los recursos solicitados, las acciones y los datos visibles representativos. El QR y el enlace de la credencial apuntan al montaje actual.

Treinta pares quedaron sin diferencias por encima del umbral. La mayor diferencia fue del **0,912 %** de los píxeles en la credencial pública de escritorio, donde cambiaron el código QR y las fechas de la fixture.

![Comparación de la portada desktop y móvil](paridad-portada.jpg)

![Comparación del panel empresarial y de la credencial pública](paridad-flujos.jpg)

[Métricas de los 38 pares](comparacion-visual.json) · [Trazas de navegación](navegacion.json)

## Verificaciones pendientes

Quedan por ejecutar el arranque con Docker en la revisión publicada y el pipeline remoto de Jenkins con su Quality Gate. El canje institucional se comprueba con una sesión simulada que ejercita allauth, CSRF y CORS. El inicio de sesión con cuentas reales de Google Workspace requiere credenciales institucionales.
