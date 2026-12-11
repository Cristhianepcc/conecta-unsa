# Bloque 11 · Entorno de desarrollo

`make dev` y `.\dev.ps1` delegan en `scripts/dev.sh`. El script verifica la disponibilidad de Compose y del motor Linux, genera `.env.compose` una sola vez e identifica la imagen por los archivos de su construcción. Espera la comprobación de salud de PostgreSQL, aplica migraciones, completa las semillas base, inicia Django y comprueba la interfaz Django, el frontend REST y la portada de la API. La edición del código se refleja mediante el montaje del repositorio y la recarga de Django. [Inicio rápido](../../../../README.md#inicio-rápido)

## Persistencia, aislamiento y CI

- El servicio de desarrollo conserva el volumen existente `pgdata` y los archivos locales de `media/`. La preparación serializa las migraciones y las semillas base mediante un bloqueo de sesión en PostgreSQL. Las semillas conservan parámetros, pesos, reglas y grupos afines ya configurados.
- La demostración se carga de forma explícita. El modo local evita las descargas de imágenes y la actualización de cuentas externas de la demo de exhibición. La contraseña de prueba se genera junto con la configuración de Compose.
- El servicio PostgreSQL de pruebas tiene almacenamiento efímero, credenciales propias y una base de prueba por ejecución. Django sirve cada recorrido desde su propio servidor de pruebas y el correo usa memoria.
- Jenkins reutiliza `scripts/tasks.sh` para BDD, pruebas de aplicaciones y REST, Selenium y cobertura. Conserva los contenedores, la red existente, los nombres de informes JUnit, `coverage.xml`, SonarScanner y Quality Gate. La configuración de despliegue sigue en `railway.json`.

## Verificación con Docker en Windows

El propietario del repositorio ejecutó `.\dev.ps1 validate` con Docker real en Windows y aportó estos resultados.

| Comprobación | Resultado aportado |
| --- | --- |
| Django | Configuración sin problemas y ninguna migración pendiente de generar. |
| OpenAPI | Validación satisfactoria. |
| BDD | 13 features Gherkin, 8 colecciones Postman y 78 escenarios concordantes. |
| pytest | 238 pruebas y 43 subpruebas aprobadas en 185,20 segundos. |
| Advertencias | 113 advertencias no bloqueantes por ausencia de `staticfiles/` y una interfaz obsoleta de Selenium. |

[Resumen estructurado](resultados.json)

## Verificación nativa anterior

| Comprobación | Resultado observado |
| --- | --- |
| Entrada en Windows | PowerShell y GNU Make 4.4.1 ejecutaron la ayuda. Con Docker sustituido se verificaron el arranque desde una carpeta nueva con espacios y acentos, el segundo arranque, la reutilización de imagen, el paso al perfil de pruebas, la conservación de `.env` y `.env.compose`, `stop` y el guard de `reset`. |
| Modelo Compose | El binario oficial Compose 5.6.0 validó ambos perfiles. Django se publica en loopback. Los servicios PostgreSQL carecen de puertos publicados. El de pruebas usa almacenamiento efímero. [Referencia de inicio y salud](https://docs.docker.com/reference/cli/docker/compose/up/) |
| Imágenes y Newman | Docker Hub confirmó las etiquetas `python:3.13.18-slim-bookworm`, `postgres:16.16-bookworm` y `node:24.22.0-bookworm-slim`. [Python](https://hub.docker.com/_/python/tags?name=3.13.18-slim-bookworm) · [PostgreSQL](https://hub.docker.com/_/postgres/tags?name=16.16-bookworm) · [Node](https://hub.docker.com/_/node/tags?name=24.22.0-bookworm-slim) |
| Base vacía y datos existentes | En PostgreSQL 16.16 real se ejecutó la preparación desde una base vacía. El segundo arranque conservó un peso y una regla modificados. La demo cargó las convocatorias de muestra y conservó los ajustes. |
| Nueva migración | Una segunda base se preparó con Usuarios en `0006` y una cuenta preexistente. `preparar_desarrollo` aplicó `0007` y conservó la cuenta. |
| Reinicio y pantallas | Django se inició dos veces con la base preparada. `/`, `/app/`, `/api/v1/inicio/` y `/api/v1/openapi/` devolvieron HTTP 200 en ambos arranques. Los datos persistieron entre procesos. |
| BDD y OpenAPI | Se comprobó la correspondencia de las 13 features, ocho colecciones y 78 escenarios. OpenAPI se regeneró oficialmente y el inventario conserva las 35 operaciones REST. |
| Cobertura e instalación | `npm ci` instaló Newman 6.2.3 desde el lockfile. La tarea de cobertura produjo XML y HTML con las seis pruebas de arquitectura como muestra del comando. |
| Suite completa | `scripts/tasks.sh validate` terminó con 238 pruebas y 43 subpruebas aprobadas en Windows con PostgreSQL y Selenium. Newman, instalado desde el lockfile, aprobó por separado 78 solicitudes y 156 aserciones. [Resumen](resultados.json) |

La verificación inicial fue nativa porque ese host Windows carecía de Docker Engine y WSL. La ejecución posterior del propietario cubre Docker en Windows. El ciclo de contenedores en Linux y Jenkins en su servidor quedan pendientes de verificación.

Para reproducir la verificación con el motor disponible, usa un clon limpio, ejecuta `dev`, carga la demostración con `seed`, ejecuta `restart` y comprueba las dos interfaces y la persistencia. `validate` verifica Django, OpenAPI, BDD, Newman y Selenium con la base de pruebas separada.
