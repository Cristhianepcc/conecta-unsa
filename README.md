<img src="frontend/logo-unsa.png" width="190" alt="Universidad Nacional de San Agustín" align="right">

# CONECTA UNSA

**Universidad Nacional de San Agustín · Ingeniería de Software II · Proyecto final 2026-B**

Bolsa de Trabajo universitaria que reúne convocatorias con recomendaciones por perfil y moderación institucional. La postulación continúa en el medio indicado por la empresa.

| Integrante | GitHub |
| --- | --- |
| Taipe Huanca, Cristhian Luis | [Cristhianepcc](https://github.com/Cristhianepcc) |
| Enao Vilca, Roberto Enao | [rcenaov](https://github.com/rcenaov) |
| Llosa Manchego, Fernando Enrique | [Fllosam](https://github.com/Fllosam) |
| Valdez Aguero, Ronald Reynaldo | [chriistmas](https://github.com/chriistmas) |
| Postigo Cabana, Juan Carlos | [JPostigo48](https://github.com/JPostigo48) |
| Morales Tacca, Luis Fernando | [luissfernando](https://github.com/luissfernando) |

[![Indicadores de CONECTA UNSA: 7 contextos, 16 familias de contratos, 36 operaciones, 19 pantallas, 76 escenarios y 8 colecciones](docs/diagrams/desarrollo/indicadores.svg#gh-light-mode-only)](docs/diagrams/desarrollo/indicadores.svg#gh-light-mode-only)
[![Indicadores de CONECTA UNSA: 7 contextos, 16 familias de contratos, 36 operaciones, 19 pantallas, 76 escenarios y 8 colecciones](docs/diagrams/desarrollo/indicadores.svg#gh-dark-mode-only)](docs/diagrams/desarrollo/indicadores.svg#gh-dark-mode-only)

Los inventarios corresponden a `5083f08` de `origin/development`, revisión incluida en `main@e6f5162`. Las 19 pantallas corresponden al alcance de la regresión visual del frontend único. Los 76 escenarios se distribuyen en 12 features. [Contextos y contratos](docs/architecture/context-map.md) · [OpenAPI](docs/openapi.yaml) · [Gherkin](docs/bdd/) · [Colecciones](docs/postman/) · [Regresión visual](docs/evidencias/practica-08/bloque-13/validaciones.md)

**Índice**

1. [Proyecto y funcionalidades](#01-proyecto-y-funcionalidades)
2. [Tecnologías y gestión del desarrollo](#02-tecnologías-y-gestión-del-desarrollo)
3. [Arquitectura y diseño de software](#03-arquitectura-y-diseño-de-software)
4. [API REST y especificación BDD](#04-api-rest-y-especificación-bdd)
5. [Pruebas y calidad del software](#05-pruebas-y-calidad-del-software)
6. [Integración y despliegue continuo](#06-integración-y-despliegue-continuo)

## 01. Proyecto y funcionalidades

La Bolsa de Trabajo centraliza oportunidades que antes quedaban dispersas y ofrece una bandeja institucional de revisión. Cada persona puede encontrar convocatorias pertinentes, revisar requisitos y salir por el canal de postulación del empleador, como un formulario externo o un correo. CONECTA registra la interacción. La recepción de CV, evaluación y contratación se gestionan en el destino externo. [Requisitos del proyecto](specs/) · [Flujo de postulación](docs/api/contratos-v1.md#convocatorias)

[![Ecosistema de Talento, Empresas y Bolsa de Trabajo](docs/diagrams/negocio/actores.svg#gh-light-mode-only)](docs/diagrams/negocio/actores.svg#gh-light-mode-only)
[![Ecosistema de Talento, Empresas y Bolsa de Trabajo](docs/diagrams/negocio/actores.svg#gh-dark-mode-only)](docs/diagrams/negocio/actores.svg#gh-dark-mode-only)

| Actor | Acciones |
| --- | --- |
| Estudiantes y egresados | Completar perfil y preferencias, explorar el feed de Matching, guardar oportunidades, consultar historial y avisos, gestionar credenciales y habilitar su versión pública con consentimiento. |
| Empresas y reclutadores | Registrar empresa, editar su ficha, enviar convocatorias, corregir observaciones y consultar métricas de interacción. |
| Administradores de la Bolsa de Trabajo | Revisar alertas, aprobar, observar o rechazar convocatorias y difundir comunicados institucionales. |

[![Casos de uso UML y frontera de CONECTA UNSA](docs/diagrams/negocio/casos-de-uso.svg#gh-light-mode-only)](docs/diagrams/negocio/casos-de-uso.svg#gh-light-mode-only)
[![Casos de uso UML y frontera de CONECTA UNSA](docs/diagrams/negocio/casos-de-uso.svg#gh-dark-mode-only)](docs/diagrams/negocio/casos-de-uso.svg#gh-dark-mode-only)

[![Flujo general: envío, moderación, recomendación y salida externa](docs/diagrams/negocio/flujo-negocio.svg#gh-light-mode-only)](docs/diagrams/negocio/flujo-negocio.svg#gh-light-mode-only)
[![Flujo general: envío, moderación, recomendación y salida externa](docs/diagrams/negocio/flujo-negocio.svg#gh-dark-mode-only)](docs/diagrams/negocio/flujo-negocio.svg#gh-dark-mode-only)

El envío puede publicar automáticamente cuando la empresa está verificada, alcanza al menos 80 % de transparencia y carece de alertas. Los demás envíos válidos pasan a revisión. Ante una observación, la empresa puede corregir y reenviar. [Reglas de publicación](apps/convocatorias/flujo.py) · [Reglas de moderación](apps/convocatorias/dominio/moderacion.py) · [Afinidad](matching.md) · [Notificaciones](notificaciones.md)

[![Máquina de estados de una convocatoria](docs/diagrams/negocio/ciclo-convocatoria.svg#gh-light-mode-only)](docs/diagrams/negocio/ciclo-convocatoria.svg#gh-light-mode-only)
[![Máquina de estados de una convocatoria](docs/diagrams/negocio/ciclo-convocatoria.svg#gh-dark-mode-only)](docs/diagrams/negocio/ciclo-convocatoria.svg#gh-dark-mode-only)

### Interfaces de referencia

| Talento · Feed recomendado | Bolsa de Trabajo · Revisión |
| --- | --- |
| ![Captura real del feed de Talento](docs/evidencias/practica-08/bloque-10/capturas/rest/feed-escritorio.png) | ![Captura real del panel de revisión](docs/evidencias/practica-08/bloque-10/capturas/rest/revision-escritorio.png) |

Capturas de la regresión REST del Bloque 10 con datos de prueba. El Bloque 13 documenta la paridad tras retirar las vistas Django de negocio. [Editor empresarial](docs/evidencias/practica-08/bloque-10/capturas/rest/publicar-escritorio.png) · [Comparación de portada y flujos en el Bloque 13](docs/evidencias/practica-08/bloque-13/validaciones.md#regresión-visual) · [Diseño de pantallas](paginas.md) · [Sistema de diseño](SISTEMA-DISENO.md)

<details>
<summary>Especificaciones de producto y diseño visual</summary>

[Flujo administrativo](flujo-admin.md) · [Perfil y preferencias](perfil-preferencias.md) · [Taxonomía UNSA](taxonomia-unsa.md) · [Identidad visual](branding.md) · [Auditoría de portada](landing-audit.md) · [Comparación histórica de interfaces](docs/evidencias/practica-08/bloque-10/comparacion-visual.md)

</details>

## 02. Tecnologías y gestión del desarrollo

[![Stack verificado del navegador, servidor y automatización](docs/diagrams/desarrollo/stack.svg#gh-light-mode-only)](docs/diagrams/desarrollo/stack.svg#gh-light-mode-only)
[![Stack verificado del navegador, servidor y automatización](docs/diagrams/desarrollo/stack.svg#gh-dark-mode-only)](docs/diagrams/desarrollo/stack.svg#gh-dark-mode-only)

| Responsabilidad | Tecnología verificada en el repositorio |
| --- | --- |
| Aplicación | Python **3.13.18**, Django **6.0.6**, Django REST Framework **3.17.2**, drf-spectacular **0.30.0** y Gunicorn **26.0.0**. [Imagen](Dockerfile) · [Dependencias](requirements.txt) |
| Interfaz | HTML, CSS y JavaScript modular, Tailwind **3.4.17**, Alpine **3.17.6**, Lucide **1.89.0**, Inter y qrcode-generator **2.0.4**. [Shell](frontend/index.html) |
| Persistencia | PostgreSQL **16.16** en Compose y CI, Django ORM y psycopg **3.3.4**. [Compose](docker-compose.yml) · [Dependencias](requirements.txt) |
| Verificación | pytest **9.1.0**, Coverage **7.6.10**, Selenium **4.26.0**, Newman **6.2.3**, Node **24.22.0** y JMeter **5.6.3**. ZAP **2.17.1** corresponde a los JSON archivados. [Lockfile](scripts/postman/package-lock.json) · [Pipeline](Jenkinsfile) · [ZAP #11](archive/tmp/zap-11.json) |
| Colaboración y entrega | Git, GitHub, GitHub Projects, Docker, Docker Compose, Jenkins y SonarQube. Compose requiere `up --wait` y `--wait-timeout`. Las versiones del controlador Jenkins y del servidor SonarQube dependen de la instalación del equipo. [Tareas](scripts/dev.sh) · [SonarScanner](sonar-project.properties) |

[![Mapa de carpetas de código, documentación y automatización](docs/diagrams/desarrollo/repositorio.svg#gh-light-mode-only)](docs/diagrams/desarrollo/repositorio.svg#gh-light-mode-only)
[![Mapa de carpetas de código, documentación y automatización](docs/diagrams/desarrollo/repositorio.svg#gh-dark-mode-only)](docs/diagrams/desarrollo/repositorio.svg#gh-dark-mode-only)

[Propuesta histórica de stack](stack-conecta-unsa.md) · [Validación de Docker en Windows](docs/evidencias/practica-08/bloque-11/README.md)

### Ramas, Kanban y trazabilidad

El historial demuestra integración de ramas temáticas en `development` mediante PR y commits de merge. El PR #64 integra la paridad visual y el retiro de vistas de negocio. En las referencias inspeccionadas, `main@e6f5162` es descendiente directo de `origin/development@5083f08`. Su commit adicional contiene informes, documentación y un ajuste de `.gitignore`. La promoción a `main` y la publicación de una release son hitos del flujo objetivo. No hay tags en la copia inspeccionada ni una release final acreditada en la evidencia disponible. [PR #64](https://github.com/Cristhianepcc/conecta-unsa/pull/64) · [Historial de integraciones](docs/evidencias/practica-08/semana-3/integraciones.md)

[![Git: historial comprobado y flujo objetivo de release](docs/diagrams/desarrollo/ramas.svg#gh-light-mode-only)](docs/diagrams/desarrollo/ramas.svg#gh-light-mode-only)
[![Git: historial comprobado y flujo objetivo de release](docs/diagrams/desarrollo/ramas.svg#gh-dark-mode-only)](docs/diagrams/desarrollo/ramas.svg#gh-dark-mode-only)

El ciclo Kanban sirve para organizar y revisar trabajo en GitHub Projects. Los estados del diagrama describen el flujo objetivo. La auditoría previa registró permisos insuficientes para consultar el tablero. Los vínculos issue → commit → PR sí constan en las evidencias versionadas. [GitHub Projects](https://github.com/Cristhianepcc/conecta-unsa/projects) · [Auditoría de trazabilidad](docs/evidencias/practica-08/validacion-y-trazabilidad.md)

[![Flujo Kanban objetivo del equipo](docs/diagrams/desarrollo/kanban.svg#gh-light-mode-only)](docs/diagrams/desarrollo/kanban.svg#gh-light-mode-only)
[![Flujo Kanban objetivo del equipo](docs/diagrams/desarrollo/kanban.svg#gh-dark-mode-only)](docs/diagrams/desarrollo/kanban.svg#gh-dark-mode-only)

| Solicitud | Implementación | Integración |
| --- | --- | --- |
| [#33 · Context Map](https://github.com/Cristhianepcc/conecta-unsa/issues/33) | [`d83e48f` · decisiones y fronteras](https://github.com/Cristhianepcc/conecta-unsa/commit/d83e48f) | [PR #38](https://github.com/Cristhianepcc/conecta-unsa/pull/38) |
| [#29 · Separación de Convocatorias y Matching](https://github.com/Cristhianepcc/conecta-unsa/issues/29) | [`47a248d` · políticas y referencias](https://github.com/Cristhianepcc/conecta-unsa/commit/47a248d) | [PR #43](https://github.com/Cristhianepcc/conecta-unsa/pull/43) |
| [#32 · Matching por proyecciones](https://github.com/Cristhianepcc/conecta-unsa/issues/32) | [`0d0b4d6` · políticas sobre proyecciones](https://github.com/Cristhianepcc/conecta-unsa/commit/0d0b4d6) | [PR #44](https://github.com/Cristhianepcc/conecta-unsa/pull/44) |

[![Trazabilidad del issue 32 al commit, PR y rama de integración](docs/diagrams/desarrollo/trazabilidad.svg#gh-light-mode-only)](docs/diagrams/desarrollo/trazabilidad.svg#gh-light-mode-only)
[![Trazabilidad del issue 32 al commit, PR y rama de integración](docs/diagrams/desarrollo/trazabilidad.svg#gh-dark-mode-only)](docs/diagrams/desarrollo/trazabilidad.svg#gh-dark-mode-only)

### Inicio rápido

**Linux** requiere Git, Bash, GNU Make y Docker Engine con Compose. **Windows** requiere Git, PowerShell y Docker Desktop en modo de contenedores Linux.

```bash
git clone https://github.com/Cristhianepcc/conecta-unsa.git
cd conecta-unsa
make dev
```

```powershell
git clone https://github.com/Cristhianepcc/conecta-unsa.git
Set-Location conecta-unsa
.\dev.ps1
```

Abre [la aplicación local](http://127.0.0.1:8000/). El arranque prepara `.env.compose`, espera a PostgreSQL, migra y comprueba el shell y la API. Para cargar datos sintéticos usa `make seed` o `.\dev.ps1 seed`. El acceso de demo usa la contraseña generada en `.env.compose` y requiere `DEBUG`, `DEMO_MODE` y `FRONTEND_DEMO_LOGIN`. `DEV_PORT` cambia el puerto local y `make logs` o `.\dev.ps1 logs db web` muestran el arranque. El correo se escribe en consola. [Configuración de desarrollo](EMPEZAR-AQUI.md) · [Datos de demostración](SEED.md) · [Django Admin](http://127.0.0.1:8000/admin/)

<details>
<summary>Comandos y configuración de desarrollo</summary>

| Linux | Windows | Tarea |
| --- | --- | --- |
| `make help` | `.\dev.ps1 help` | Mostrar todos los comandos. |
| `make setup` | `.\dev.ps1 setup` | Validar Compose y preparar configuración e imagen. |
| `make dev` | `.\dev.ps1` | Preparar, migrar y comprobar el shell en `/`, su módulo y la API. |
| `make up` | `.\dev.ps1 up` | Alias de `dev`. |
| `make build` | `.\dev.ps1 build` | Construir la imagen de aplicación y herramientas. |
| `make stop` | `.\dev.ps1 stop` | Detener servicios y conservar el volumen. |
| `make restart` | `.\dev.ps1 restart` | Reiniciar Django y PostgreSQL y aplicar las migraciones pendientes. |
| `make logs` | `.\dev.ps1 logs` | Seguir los registros de servicios. |
| `make migrate` | `.\dev.ps1 migrate` | Aplicar migraciones al PostgreSQL de desarrollo. |
| `make seed` | `.\dev.ps1 seed` | Cargar la demostración local de forma explícita. |
| `make check` | `.\dev.ps1 check` | Comprobar Django, modelos y migraciones pendientes. |
| `make test` | `.\dev.ps1 test` | Ejecutar pytest completo. |
| `make test-unit` | `.\dev.ps1 test-unit` | Ejecutar pruebas de aplicaciones y arquitectura. |
| `make test-api` | `.\dev.ps1 test-api` | Verificar REST, OpenAPI y Newman. |
| `make test-functional` | `.\dev.ps1 test-functional` | Ejecutar Selenium. |
| `make functional-test` | `.\dev.ps1 functional-test` | Alias de `test-functional`. |
| `make test-bdd` | `.\dev.ps1 test-bdd` | Validar correspondencia entre Gherkin y Postman. |
| `make test-newman` | `.\dev.ps1 test-newman` | Ejecutar la aceptación HTTP en PostgreSQL de pruebas. |
| `make coverage` | `.\dev.ps1 coverage` | Medir cobertura y producir `coverage.xml` y `htmlcov/`. |
| `make openapi` | `.\dev.ps1 openapi` | Regenerar y validar la especificación. |
| `make validate` | `.\dev.ps1 validate` | Arrancar y comprobar Django, OpenAPI, BDD y la suite completa. |
| `make functional-report` | `.\dev.ps1 functional-report` | Generar el informe JUnit de Selenium para SonarQube. |
| `make sonar` | `.\dev.ps1 sonar` | Ejecutar SonarScanner con `SONAR_TOKEN`. |
| `make collectstatic` | `.\dev.ps1 collectstatic` | Recopilar los estáticos de Django. |
| `make shell` | `.\dev.ps1 shell` | Abrir la consola de Django. |
| `make down` | `.\dev.ps1 down` | Retirar contenedores y redes conservando los volúmenes. |
| `make clean` | `.\dev.ps1 clean` | Retirar contenedores y redes conservando los volúmenes. |
| `make reset` | `.\dev.ps1 reset` | Eliminar el volumen del entorno local. Requiere `RESET_DATA=1`. |

Los informes JUnit, el resultado de Newman y las capturas quedan en `tmp/`.

Para Google Workspace configura `GOOGLE_CLIENT_ID` y `GOOGLE_CLIENT_SECRET` en el entorno local y registra el callback `/accounts/google/login/callback/` con el origen correspondiente. El acceso empresarial utiliza su entrada propia. [Roles y autenticación](auth-roles.md) · [Makefile](Makefile) · [PowerShell](dev.ps1) · [Tareas compartidas](scripts/tasks.sh)

</details>

## 03. Arquitectura y diseño de software

### 3.1. Evolución arquitectónica

[![Arquitectura original con vistas Django, modelos y plantillas](docs/diagrams/arquitectura/mtv.svg#gh-light-mode-only)](docs/diagrams/arquitectura/mtv.svg#gh-light-mode-only)
[![Arquitectura original con vistas Django, modelos y plantillas](docs/diagrams/arquitectura/mtv.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/mtv.svg#gh-dark-mode-only)

[![Arquitectura desplegada como frontend, Django modular y PostgreSQL](docs/diagrams/arquitectura/actual.svg#gh-light-mode-only)](docs/diagrams/arquitectura/actual.svg#gh-light-mode-only)
[![Arquitectura desplegada como frontend, Django modular y PostgreSQL](docs/diagrams/arquitectura/actual.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/actual.svg#gh-dark-mode-only)

[![Comparación de responsabilidades y dependencias antes y después de la refactorización](docs/diagrams/arquitectura/evolucion.svg#gh-light-mode-only)](docs/diagrams/arquitectura/evolucion.svg#gh-light-mode-only)
[![Comparación de responsabilidades y dependencias antes y después de la refactorización](docs/diagrams/arquitectura/evolucion.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/evolucion.svg#gh-dark-mode-only)

El diagnóstico de Práctica 08 encontró vistas con reglas y composición, navegación ORM entre apps, importaciones recíprocas y flujos con dependencias implícitas. La refactorización introdujo políticas y contratos Python, referencias por ID, orquestación transversal y guardas automatizadas. Después se incorporaron REST v1 y JWT. La paridad visual permitió retirar las vistas Django de negocio y conservar autenticación, recuperación y administración técnica. [Diagnóstico sobre `570fd1a`](docs/architecture/diagnostico.md) · [Plan de migración](docs/architecture/plan-migracion.md) · [Cambios por bloque](docs/architecture/implementacion-bloques-3-a-5.md) · [Retiro de vistas](docs/evidencias/practica-08/bloque-13/README.md) · [Diagrama previo](docs/diagrams/arquitectura.svg)

### 3.2. Domain-Driven Design

Una frontera se define por quién decide la regla, posee los datos y publica su significado en el lenguaje del negocio. **Convocatorias y Matching** forman el núcleo. Los otros cinco contextos soportan identidad, empresas, catálogo, configuración y avisos. El padrón se integra mediante una **capa anticorrupción (ACL)** que traduce la fuente al resultado local y resuelve una carrera activa. El proveedor actual usa datos demo. [Glosario](specs/glosario.md) · [Mapa documentado](docs/architecture/context-map.md) · [Adaptador de padrón](apps/integraciones/padron.py)

[![Context Map completo. Cada flecha va del consumidor al proveedor y muestra su contrato C01–C16](docs/diagrams/arquitectura/context-map.svg#gh-light-mode-only)](docs/diagrams/arquitectura/context-map.svg#gh-light-mode-only)
[![Context Map completo. Cada flecha va del consumidor al proveedor y muestra su contrato C01–C16](docs/diagrams/arquitectura/context-map.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/context-map.svg#gh-dark-mode-only)

| Contexto | Propiedad, lenguaje y contratos |
| --- | --- |
| Configuración operativa · `core` | Parámetros legales, pesos, elegibilidad y allowlist. **C01–C03**. |
| Taxonomía académica · `taxonomia` | Área, facultad, carrera, grupo afín y expansión a carreras activas. **C04**. |
| Identidad y Talento · `usuarios` | Identidad, rol, consentimiento, perfil, preferencias y credenciales. **C05–C07**. |
| Empresas · `empresas` | Empresa, RUC, reclutador, activación y verificación. **C08**. |
| Convocatorias · `convocatorias` | Convocatoria, carreras objetivo, alertas, estados, interacciones y destino. **C09–C13**. |
| Matching · `matching` | Elegibilidad, ranking, afinidad y alcance. Calcula proyecciones sin tablas de negocio propias. **C14**. |
| Notificaciones · `notificaciones` | Avisos, lectura, comunicados y registro de envíos. **C15**. |
| ACL de padrón · `integraciones` | Traduce la consulta de DNI a `ResultadoPadron`. **C16**. |

`Convocatoria` y `PerfilTalento` tienen identidad. Las reglas de transición se concentran alrededor de la convocatoria y las operaciones de credenciales alrededor de su perfil, sin un repositorio de agregados explícito. `PonderacionTransparencia` es un valor inmutable sin identidad persistente que cruza el contrato C02. `FichaConvocatoria`, `PerfilMatching` y `Recomendacion` son DTOs de intercambio. Políticas como `compatibilidad` calculan resultados sobre proyecciones. [Modelo de Convocatorias](apps/convocatorias/models.py) · [Configuración C02](apps/core/aplicacion/configuracion.py) · [Contratos C01–C16](docs/architecture/contratos-internos.md) · [Context Map previo](docs/diagrams/contextos.svg) · [Trazabilidad](docs/architecture/trazabilidad.md)

### 3.3. Arquitectura en capas

[![Presentación, composición, aplicación, dominio e infraestructura, con dependencias reales](docs/diagrams/arquitectura/capas.svg#gh-light-mode-only)](docs/diagrams/arquitectura/capas.svg#gh-light-mode-only)
[![Presentación, composición, aplicación, dominio e infraestructura, con dependencias reales](docs/diagrams/arquitectura/capas.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/capas.svg#gh-dark-mode-only)

| Capa | Ubicación y responsabilidad |
| --- | --- |
| Presentación | [`frontend/`](frontend/) y [`conecta_unsa/api/`](conecta_unsa/api/). Interfaz, rutas, permisos, validación y traducción HTTP. |
| Aplicación | [`apps/convocatorias/aplicacion/`](apps/convocatorias/aplicacion/) y paquetes equivalentes. Casos de uso, transacciones y proyecciones. |
| Dominio | [`apps/convocatorias/dominio/`](apps/convocatorias/dominio/) y [`apps/matching/dominio/`](apps/matching/dominio/). Políticas, estados y cálculos aislados de Django. |
| Infraestructura | [`apps/convocatorias/infraestructura/`](apps/convocatorias/infraestructura/), [modelos](apps/convocatorias/models.py) y [migraciones](apps/convocatorias/migrations/). ORM, consultas, esquema y adaptadores. |
| Composición transversal | [`conecta_unsa/composicion/`](conecta_unsa/composicion/). Coordina casos que cruzan fronteras y necesitan una secuencia o transacción compartida. |

[![Capas de Convocatorias y acceso al ORM desde aplicación](docs/diagrams/arquitectura/capas-convocatorias.svg#gh-light-mode-only)](docs/diagrams/arquitectura/capas-convocatorias.svg#gh-light-mode-only)
[![Capas de Convocatorias y acceso al ORM desde aplicación](docs/diagrams/arquitectura/capas-convocatorias.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/capas-convocatorias.svg#gh-dark-mode-only)

La separación aísla las políticas. Los servicios de aplicación conservan acceso directo al ORM propio en varios flujos. [Ejemplo de servicio de aplicación](apps/convocatorias/aplicacion/editor.py) · [Arquitectura física](docs/architecture/arquitectura-objetivo.md) · [Diagrama previo de capas](docs/diagrams/capas-convocatorias.svg)

### 3.4. Comunicación entre módulos

#### A. REST llama directamente a aplicación

[![Lectura de avisos: adaptador REST a servicio de Notificaciones](docs/diagrams/arquitectura/rest-aplicacion.svg#gh-light-mode-only)](docs/diagrams/arquitectura/rest-aplicacion.svg#gh-light-mode-only)
[![Lectura de avisos: adaptador REST a servicio de Notificaciones](docs/diagrams/arquitectura/rest-aplicacion.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/rest-aplicacion.svg#gh-dark-mode-only)

```python
ids = validar(EstadoLectura, request.data).get("ids")
usuario_id = request.actor.usuario_id
actualizadas = marcar_leidas(usuario_id, ids=ids)
return datos({"actualizadas": actualizadas, "sin_leer": no_leidas(usuario_id)})
```

`Lectura.patch()` transforma la solicitud y Notificaciones ejecuta el cambio sobre registros propios del actor. [Controlador](conecta_unsa/api/notificaciones.py#L29) · [Aplicación](apps/notificaciones/aplicacion/avisos.py)

#### B. Un contexto consume contratos públicos de otros

[![Matching recibe datos de Usuarios, Configuración y Convocatorias](docs/diagrams/arquitectura/contratos-directos.svg#gh-light-mode-only)](docs/diagrams/arquitectura/contratos-directos.svg#gh-light-mode-only)
[![Matching recibe datos de Usuarios, Configuración y Convocatorias](docs/diagrams/arquitectura/contratos-directos.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/contratos-directos.svg#gh-dark-mode-only)

```python
def _evaluar(perfil, candidata):
    puntaje, motivos = politicas.puntuar(perfil, candidata)
    porcentaje, chips = politicas.compatibilidad(perfil, candidata)
    return Recomendacion(candidata, puntaje, tuple(motivos), porcentaje, tuple(chips))
```

`feed()` consulta el perfil **C06**, los tipos habilitados **C01** y las candidatas por lote **C09**. Las políticas filtran elegibilidad y calculan puntaje y porcentaje a partir de esas proyecciones. [Aplicación de Matching](apps/matching/aplicacion/recomendaciones.py#L32) · [Políticas](apps/matching/dominio/politicas.py)

#### C. El controlador REST combina contratos

[![El detalle REST enriquece la ficha con afinidad y guardado](docs/diagrams/arquitectura/combinacion-rest.svg#gh-light-mode-only)](docs/diagrams/arquitectura/combinacion-rest.svg#gh-light-mode-only)
[![El detalle REST enriquece la ficha con afinidad y guardado](docs/diagrams/arquitectura/combinacion-rest.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/combinacion-rest.svg#gh-dark-mode-only)

```python
consultas.registrar_vista(actor.usuario_id, id)
return datos(convocatoria_detalle(ficha, evaluar(actor.usuario_id, ficha),
                                  id in consultas.ids_guardados(actor.usuario_id)))
```

Después de verificar visibilidad, el controlador registra la interacción **C11**, pide afinidad **C14**, consulta el guardado y arma la respuesta. Convocatorias conserva la autoridad sobre visibilidad e interacciones. [Controlador de detalle](conecta_unsa/api/convocatorias.py#L107)

#### D. La composición orquesta una escritura transversal

[![El orquestador usa C13, C08 y C15 para coordinar la observación](docs/diagrams/arquitectura/orquestacion.svg#gh-light-mode-only)](docs/diagrams/arquitectura/orquestacion.svg#gh-light-mode-only)
[![El orquestador usa C13, C08 y C15 para coordinar la observación](docs/diagrams/arquitectura/orquestacion.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/orquestacion.svg#gh-dark-mode-only)

```python
resultado = decidir_revision(actor, convocatoria_id, accion, comentario)
observacion = resultado["observacion"]
```

El resultado transporta los datos necesarios para decidir el aviso. La composición encapsula el orden y la atomicidad. La entrada de detalle anterior muestra que cruzar contextos por sí solo no requiere pasar por composición. La decisión depende del propietario del caso, la dirección de las dependencias, los pasos coordinados y el límite transaccional. [Orquestador](conecta_unsa/composicion/moderacion.py)

### 3.5. Glue Code y atomicidad

`POST /api/v1/admin/convocatorias/{id}/revision/` resuelve el entero `id` y llama a `Revisar.post()`. DRF autentica el JWT, resuelve el actor, exige rol de administración y valida acción y comentario. `decidir_revision()` vuelve a comprobar el rol, toma un bloqueo de fila con `select_for_update()` y aplica la transición. El ORM guarda estado y comentario en PostgreSQL. Si hay observación y reclutador vinculado, se crea el aviso. La respuesta `200` incluye `id`, `estado`, `comentario_revision` y `fecha_publicacion`. [Ruta](conecta_unsa/api/urls.py#L42) · [Permisos](conecta_unsa/api/base.py#L110) · [Controlador](conecta_unsa/api/core.py#L93) · [Bloqueo y transición](apps/convocatorias/aplicacion/moderacion.py#L120)

[![Secuencia UML de COR-04 desde REST hasta la confirmación de la transacción](docs/diagrams/arquitectura/secuencia-moderacion.svg#gh-light-mode-only)](docs/diagrams/arquitectura/secuencia-moderacion.svg#gh-light-mode-only)
[![Secuencia UML de COR-04 desde REST hasta la confirmación de la transacción](docs/diagrams/arquitectura/secuencia-moderacion.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/secuencia-moderacion.svg#gh-dark-mode-only)

```python
@transaction.atomic
def revisar(actor, convocatoria_id, accion, comentario=""):
    resultado = decidir_revision(actor, convocatoria_id, accion, comentario)
    observacion = resultado["observacion"]
    if observacion:
        destinatario = reclutador_de_empresa(observacion["empresa_id"])
        if destinatario is not None:
            crear_aviso_observacion(
                destinatario, observacion["titulo"], observacion["comentario"],
            )
    return resultado
```

[Punto de composición y código original](conecta_unsa/composicion/moderacion.py#L9) · [C08 · Reclutador](apps/empresas/aplicacion/contratos.py) · [C15 · Aviso](apps/notificaciones/aplicacion/avisos.py)

[![Ejecución del Glue Code con condiciones de observación y destinatario](docs/diagrams/arquitectura/glue-code.svg#gh-light-mode-only)](docs/diagrams/arquitectura/glue-code.svg#gh-light-mode-only)
[![Ejecución del Glue Code con condiciones de observación y destinatario](docs/diagrams/arquitectura/glue-code.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/glue-code.svg#gh-dark-mode-only)

El bloque exterior `@transaction.atomic` comparte la transacción de PostgreSQL entre los servicios. El bloque interno de C13 puede terminar y conservar su escritura pendiente hasta el commit exterior. El bloqueo evita decidir simultáneamente sobre la misma fila dentro de este flujo. Una excepción de la creación de aviso se propaga y revierte la escritura previa. Aprobar, rechazar u observar sin reclutador vinculado puede persistir la decisión sin aviso. [Flujo REST previo](docs/diagrams/flujo-rest.svg)

[![Commit conjunto de convocatoria observada y aviso](docs/diagrams/arquitectura/transaccion-exitosa.svg#gh-light-mode-only)](docs/diagrams/arquitectura/transaccion-exitosa.svg#gh-light-mode-only)
[![Commit conjunto de convocatoria observada y aviso](docs/diagrams/arquitectura/transaccion-exitosa.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/transaccion-exitosa.svg#gh-dark-mode-only)

[![Rollback que conserva el estado pendiente y el comentario vacío](docs/diagrams/arquitectura/rollback.svg#gh-light-mode-only)](docs/diagrams/arquitectura/rollback.svg#gh-light-mode-only)
[![Rollback que conserva el estado pendiente y el comentario vacío](docs/diagrams/arquitectura/rollback.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/rollback.svg#gh-dark-mode-only)

La prueba `test_fallo_de_aviso_revierte_estado_y_comentario` vincula un reclutador, fuerza `RuntimeError` en C15 y recarga la convocatoria desde la base. Comprueba estado `pendiente` y comentario vacío. La prueba verifica la reversión de la escritura de C13 en esa ruta de fallo. [Prueba de rollback](apps/convocatorias/test_contratos.py#L30)

### 3.6. Modelo de dominio y persistencia

[![UML de clases del dominio: entidades principales y proyección de Matching](docs/diagrams/arquitectura/clases-dominio.svg#gh-light-mode-only)](docs/diagrams/arquitectura/clases-dominio.svg#gh-light-mode-only)
[![UML de clases del dominio: entidades principales y proyección de Matching](docs/diagrams/arquitectura/clases-dominio.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/clases-dominio.svg#gh-dark-mode-only)

[![UML de clases de Convocatorias](docs/diagrams/arquitectura/clases-convocatorias.svg#gh-light-mode-only)](docs/diagrams/arquitectura/clases-convocatorias.svg#gh-light-mode-only)
[![UML de clases de Convocatorias](docs/diagrams/arquitectura/clases-convocatorias.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/clases-convocatorias.svg#gh-dark-mode-only)

[![UML de proyecciones y recomendaciones de Matching](docs/diagrams/arquitectura/clases-matching.svg#gh-light-mode-only)](docs/diagrams/arquitectura/clases-matching.svg#gh-light-mode-only)
[![UML de proyecciones y recomendaciones de Matching](docs/diagrams/arquitectura/clases-matching.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/clases-matching.svg#gh-dark-mode-only)

[![UML de clases de Usuarios y Notificaciones](docs/diagrams/arquitectura/clases-talento-avisos.svg#gh-light-mode-only)](docs/diagrams/arquitectura/clases-talento-avisos.svg#gh-light-mode-only)
[![UML de clases de Usuarios y Notificaciones](docs/diagrams/arquitectura/clases-talento-avisos.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/clases-talento-avisos.svg#gh-dark-mode-only)

[![UML de paquetes Django, REST, composición y contextos](docs/diagrams/arquitectura/paquetes.svg#gh-light-mode-only)](docs/diagrams/arquitectura/paquetes.svg#gh-light-mode-only)
[![UML de paquetes Django, REST, composición y contextos](docs/diagrams/arquitectura/paquetes.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/paquetes.svg#gh-dark-mode-only)

[![Propiedad lógica por contexto y PostgreSQL físico compartido](docs/diagrams/arquitectura/postgresql.svg#gh-light-mode-only)](docs/diagrams/arquitectura/postgresql.svg#gh-light-mode-only)
[![Propiedad lógica por contexto y PostgreSQL físico compartido](docs/diagrams/arquitectura/postgresql.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/postgresql.svg#gh-dark-mode-only)

Cada contexto posee lógicamente sus tablas y reglas. Se conserva una base física, con `pg_trgm` para similitud de títulos. Las relaciones dentro de un contexto siguen modeladas en Django y también se conserva la referencia compartida a cuentas de autenticación. [Modelo de datos](modelo-datos.md) · [Taxonomía](apps/taxonomia/models.py) · [Migración de `pg_trgm`](apps/core/migrations/0002_pg_trgm.py)

[![Comparación entre las referencias ORM históricas y las referencias escalares por ID](docs/diagrams/arquitectura/referencias-id.svg#gh-light-mode-only)](docs/diagrams/arquitectura/referencias-id.svg#gh-light-mode-only)
[![Comparación entre las referencias ORM históricas y las referencias escalares por ID](docs/diagrams/arquitectura/referencias-id.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/referencias-id.svg#gh-dark-mode-only)

| Migración | Cambio e integridad física |
| --- | --- |
| [Usuarios · 0006](apps/usuarios/migrations/0006_referencias_taxonomia_por_id.py) | `PerfilTalento.carrera_id` y `CarreraExtra.carrera_id` usan IDs. `SeparateDatabaseAndState` conserva columnas, FK y tabla de carreras adicionales. |
| [Convocatorias · 0004](apps/convocatorias/migrations/0004_referencias_empresa_y_carreras.py) | `Convocatoria.empresa_id` y `CarreraObjetivo.carrera_id` son escalares en Django. Se conservan las FK físicas y la unicidad de los pares. |
| [Notificaciones · 0002](apps/notificaciones/migrations/0002_historial_por_id.py) | La M2M histórica `ResumenSemanalLog.convocatorias` pasa a filas explícitas `ConvocatoriaEnviada` con FK local `resumen`, `convocatoria_id` escalar y restricción única del par. PostgreSQL conserva la FK al ID de convocatoria y aplica borrado en cascada al vínculo. |

La validación histórica comprobó migración, reversión y reaplicación con datos existentes. [Modelo de avisos](apps/notificaciones/models.py#L41) · [Evidencia de migraciones](docs/evidencias/practica-08/validacion-y-trazabilidad.md#validación-reproducida)

### 3.7. Eliminación de dependencias circulares

[![Antes y después del ciclo entre Convocatorias y Matching](docs/diagrams/arquitectura/ciclo-matching.svg#gh-light-mode-only)](docs/diagrams/arquitectura/ciclo-matching.svg#gh-light-mode-only)
[![Antes y después del ciclo entre Convocatorias y Matching](docs/diagrams/arquitectura/ciclo-matching.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/ciclo-matching.svg#gh-dark-mode-only)

Antes, la vista de Convocatorias importaba `compatibilidad` y `puntuar`, mientras Matching importaba el modelo `Convocatoria`. Hoy el adaptador REST consulta ambas fronteras para el detalle. Dentro del grafo de negocio permanece **Matching → Convocatorias (C09)**. [Vista histórica](https://github.com/Cristhianepcc/conecta-unsa/blob/a6636ead31a07d54be4bc03b218b88e6dc0d1444/apps/convocatorias/views.py#L12) · [Matching histórico](https://github.com/Cristhianepcc/conecta-unsa/blob/a6636ead31a07d54be4bc03b218b88e6dc0d1444/apps/matching/services.py#L15) · [Detalle actual](conecta_unsa/api/convocatorias.py#L107) · [Consumo de C09](apps/matching/aplicacion/recomendaciones.py#L7)

### 3.8. Principios y patrones de diseño

| Principio | Aplicación y alcance |
| --- | --- |
| SRP · Responsabilidad única | El adaptador comprueba la forma HTTP y delega el marcado al servicio del buzón. [Vista](conecta_unsa/api/notificaciones.py) · [Servicio](apps/notificaciones/aplicacion/avisos.py) |
| OCP · Abierto a extensión | `CHECKS_TRANSPARENCIA` agrupa funciones por criterio. Extender el catálogo requiere ajustar el registro y, según el criterio, sus datos. [Política](apps/convocatorias/dominio/transparencia.py) |
| LSP · Sustitución | Los adaptadores de DRF conservan el contrato base de autenticación, permisos y despacho al especializar `VistaAPI`. El alcance se limita a esa jerarquía de adaptadores. [Clase base](conecta_unsa/api/base.py#L116) |
| ISP · Segregación de interfaces | `perfil_matching` y `actor_rest` exponen datos distintos para cálculo e identidad. La segregación se define por funciones y proyecciones. [Contratos de Usuarios](apps/usuarios/aplicacion/contratos.py) |
| DIP · Inversión de dependencias | Las políticas reciben datos resueltos, con dependencias de dominio limitadas. Aplicación conserva importaciones del ORM. [Matching](apps/matching/dominio/politicas.py) · [Servicio de Convocatorias](apps/convocatorias/aplicacion/moderacion.py) |
| Clean Code · Intención explícita | `decidir_revision` y `TransicionInvalida` identifican el caso y el motivo de fallo. [Moderación](apps/convocatorias/aplicacion/moderacion.py) |
| DRY · Reutilización de reglas | Guardado de ofertas y vista previa reutilizan el dominio de transparencia. [Editor](apps/convocatorias/aplicacion/editor.py) · [Política](apps/convocatorias/dominio/transparencia.py) |
| KISS y YAGNI · Complejidad necesaria | Un comando de resumen usa un servicio Django y su adaptador de correo. El alcance actual se cubre en el proceso de aplicación. [Comando](apps/notificaciones/management/commands/enviar_resumenes.py) · [Adaptador](apps/notificaciones/infraestructura/correo.py) |
| Cohesión y acoplamiento | Convocatorias concentra transiciones y Matching consume proyecciones sin navegar el ORM de su proveedor. Los contratos siguen acoplando semánticamente a los consumidores. [Flujo](apps/convocatorias/flujo.py) · [Contrato C09](apps/convocatorias/aplicacion/consultas.py) |

| Patrón | Ejemplo |
| --- | --- |
| Service Layer | `publicar_rest` coordina publicación, permisos y persistencia. [Editor](apps/convocatorias/aplicacion/editor.py) |
| Adapter y capa anticorrupción | DRF traduce HTTP, allauth adapta Google, y `consultar_dni` traduce el padrón. [API](conecta_unsa/api/) · [Padrón](apps/integraciones/padron.py) |
| DTO y políticas | `FichaConvocatoria`, `EmpresaFicha` y `Recomendacion` cruzan fronteras. Las estrategias de transparencia despachan verificadores por criterio. [Fichas](apps/convocatorias/aplicacion/consultas.py) · [Empresas](apps/empresas/aplicacion/contratos.py) · [Transparencia](apps/convocatorias/dominio/transparencia.py) |
| Consulta encapsulada | `candidatas_vigentes` y `fichas_empresa` expresan búsquedas del propietario sobre Django ORM. [Convocatorias](apps/convocatorias/aplicacion/consultas.py) · [Decisión de Empresas](apps/empresas/ARCHITECTURE.md) |
| Orquestación | `composicion.moderacion.revisar` coordina decisión y aviso en la transacción. [Orquestación](conecta_unsa/composicion/moderacion.py) |

### 3.9. Monolito modular frente a microservicios

[![Comparación entre monolito modular y microservicios: despliegue, comunicación, persistencia, consistencia y operación](docs/diagrams/arquitectura/monolito-microservicios.svg#gh-light-mode-only)](docs/diagrams/arquitectura/monolito-microservicios.svg#gh-light-mode-only)
[![Comparación entre monolito modular y microservicios: despliegue, comunicación, persistencia, consistencia y operación](docs/diagrams/arquitectura/monolito-microservicios.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/monolito-microservicios.svg#gh-dark-mode-only)

Separar el frontend por HTTP permite alojarlo independientemente. En el backend, los contextos comparten el proceso Django, la base y el ciclo de despliegue. Esto permite transacciones locales y reduce el coste de operación. También obliga a desplegar y escalar el backend como conjunto. DDD delimita el modelo y puede aplicarse con ambas topologías. [Frontend en otro origen](frontend/README.md) · [Decisiones arquitectónicas](arquitectura.md)

### 3.10. Validación automatizada de la arquitectura

[![Pruebas de arquitectura: AST, grafo, símbolos y metadatos ORM](docs/diagrams/arquitectura/guardas.svg#gh-light-mode-only)](docs/diagrams/arquitectura/guardas.svg#gh-light-mode-only)
[![Pruebas de arquitectura: AST, grafo, símbolos y metadatos ORM](docs/diagrams/arquitectura/guardas.svg#gh-dark-mode-only)](docs/diagrams/arquitectura/guardas.svg#gh-dark-mode-only)

`test_arquitectura.py` inspecciona imports estáticos mediante AST, compara aristas con el grafo permitido y valida símbolos públicos. Usa `TopologicalSorter` para detectar ciclos. Inspecciona relaciones de los modelos Django, restringe dependencias de dominio y limita los imports de composición y de API, con excepciones explícitas para adaptadores y semillas. Estas verificaciones cubren el conjunto de archivos y modelos inspeccionados. Los imports dinámicos, SQL en ejecución, reglas de negocio y confirmación transaccional requieren otras evidencias. [Pruebas de arquitectura](conecta_unsa/test_arquitectura.py) · [Pruebas de contratos](apps/convocatorias/test_contratos.py)

## 04. API REST y especificación BDD

Los 33 contratos v1 de la Semana 3 surgieron del diseño inicial del PR #37. El editor agregó `CON-08` y `CON-09`, y el frontend único incorporó `AUTH-05` para el acceso sintético. La antigua ruta de DNI queda como evidencia histórica. Su equivalente vigente es `INT-01`. [PR #37](https://github.com/Cristhianepcc/conecta-unsa/pull/37) · [Inventario de Semana 3](docs/evidencias/practica-08/semana-3/operaciones-rest.md) · [Extensión del editor](docs/evidencias/practica-08/bloque-10/operaciones-rest.md) · [Operaciones del frontend único](docs/evidencias/practica-08/bloque-13/operaciones.md) · [Inventario vigente](docs/api/inventario.md)

[![Evolución de 33 a 36 operaciones REST](docs/diagrams/api/evolucion.svg#gh-light-mode-only)](docs/diagrams/api/evolucion.svg#gh-light-mode-only)
[![Evolución de 33 a 36 operaciones REST](docs/diagrams/api/evolucion.svg#gh-dark-mode-only)](docs/diagrams/api/evolucion.svg#gh-dark-mode-only)

Una **ruta** identifica el recurso y una **operación** combina método y ruta. El esquema de negocio contiene **36 operaciones sobre 33 rutas**. Por ejemplo, `GET` y `PUT` de `usuarios/me/perfil/` son dos operaciones. Swagger y la descarga del esquema son rutas auxiliares. [OpenAPI versionado](docs/openapi.yaml)

[![Distribución de las 36 operaciones por módulo](docs/diagrams/api/distribucion.svg#gh-light-mode-only)](docs/diagrams/api/distribucion.svg#gh-light-mode-only)
[![Distribución de las 36 operaciones por módulo](docs/diagrams/api/distribucion.svg#gh-dark-mode-only)](docs/diagrams/api/distribucion.svg#gh-dark-mode-only)

### Diseño BDD, implementación y esquema

Los escenarios Gherkin fijan la precondición (**Given**), la acción (**When**) y el resultado observable (**Then**). Esos comportamientos guiaron las rutas, permisos, serializadores y respuestas implementados con DRF. La implementación se coteja con OpenAPI **3.0.3**. `EsquemaV1` y el registro de operaciones precisan IDs y representaciones para drf-spectacular. Swagger UI visualiza el esquema y permite enviar solicitudes. Cada escenario aceptado tiene un request Postman correspondiente, ejecutable mediante Newman sobre datos preparados. [Registro de operaciones](conecta_unsa/api/esquema.py) · [Gherkin](docs/bdd/) · [Validación BDD](scripts/validar_bdd.py) · [Newman](conecta_unsa/api/test_postman.py)

[![Flujo de diseño desde el comportamiento hasta la prueba de aceptación](docs/diagrams/api/diseno-bdd.svg#gh-light-mode-only)](docs/diagrams/api/diseno-bdd.svg#gh-light-mode-only)
[![Flujo de diseño desde el comportamiento hasta la prueba de aceptación](docs/diagrams/api/diseno-bdd.svg#gh-dark-mode-only)](docs/diagrams/api/diseno-bdd.svg#gh-dark-mode-only)

[![Recorrido de una petición HTTP desde el cliente hasta la respuesta](docs/diagrams/api/solicitud.svg#gh-light-mode-only)](docs/diagrams/api/solicitud.svg#gh-light-mode-only)
[![Recorrido de una petición HTTP desde el cliente hasta la respuesta](docs/diagrams/api/solicitud.svg#gh-dark-mode-only)](docs/diagrams/api/solicitud.svg#gh-dark-mode-only)

[![Relación entre DRF, drf-spectacular, OpenAPI y Swagger UI](docs/diagrams/api/openapi.svg#gh-light-mode-only)](docs/diagrams/api/openapi.svg#gh-light-mode-only)
[![Relación entre DRF, drf-spectacular, OpenAPI y Swagger UI](docs/diagrams/api/openapi.svg#gh-dark-mode-only)](docs/diagrams/api/openapi.svg#gh-dark-mode-only)

![Captura histórica de Swagger UI en la Semana 3 de Práctica 08](docs/evidencias/practica-08/semana-3/capturas/swagger-ui.png)

La captura corresponde a Semana 3. Para ver el contrato vigente, abre [Swagger UI local](http://127.0.0.1:8000/api/v1/swagger/) o [el esquema servido](http://127.0.0.1:8000/api/v1/openapi/). `make openapi` y `.\dev.ps1 openapi` regeneran y validan el YAML. [Pruebas de consistencia](conecta_unsa/api/test_esquema.py)

### Catálogo de operaciones REST v1

Todas las rutas de las tablas son relativas a **`/api/v1/`**. Las operaciones privadas verifican JWT y permisos. El canje institucional usa sesión Django y CSRF. Renovación y cierre usan el refresh. Los éxitos devuelven `{"data": ...}` y el estado `204` lleva cuerpo vacío. Los errores controlados devuelven `{"error":{"codigo":"…","mensaje":"…","campos":{}}}`, con `campos` en validaciones. La columna **Contrato** enlaza las entradas, respuestas y códigos por módulo. [Contrato REST v1](docs/api/contratos-v1.md) · [Esquemas de entrada y salida](docs/openapi.yaml)

#### Autenticación · 5

| ID | Método | Ruta | Propósito | Parámetros relevantes | Contrato |
| --- | --- | --- | --- | --- | --- |
| AUTH-01 | `POST` | `auth/empresa/` | Autenticar una empresa | `username`, `password` | [Entrada y salida](docs/api/contratos-v1.md#autenticación-y-usuarios) |
| AUTH-02 | `POST` | `auth/institucional/` | Canjear una sesión Google Workspace verificada | Sesión Django Google y `X-CSRFToken` | [Entrada y salida](docs/api/contratos-v1.md#autenticación-y-usuarios) |
| AUTH-03 | `POST` | `auth/refresh/` | Rotar el refresh token | `refresh` | [Entrada y salida](docs/api/contratos-v1.md#autenticación-y-usuarios) |
| AUTH-04 | `POST` | `auth/logout/` | Revocar el refresh token | `refresh` | [Entrada y salida](docs/api/contratos-v1.md#autenticación-y-usuarios) |
| AUTH-05 | `POST` | `auth/demo/` | Autenticar una cuenta sintética en desarrollo | `rol`, `password` | [Entrada y salida](docs/api/contratos-v1.md#autenticación-y-usuarios) |

#### Usuarios · 8

| ID | Método | Ruta | Propósito | Parámetros relevantes | Contrato |
| --- | --- | --- | --- | --- | --- |
| USR-01 | `GET` | `usuarios/me/` | Leer la identidad autenticada | — | [Entrada y salida](docs/api/contratos-v1.md#autenticación-y-usuarios) |
| USR-02 | `GET` | `usuarios/me/perfil/` | Leer el perfil de talento | — | [Entrada y salida](docs/api/contratos-v1.md#autenticación-y-usuarios) |
| USR-03 | `PUT` | `usuarios/me/perfil/` | Completar el perfil y otorgar consentimiento | DNI, carrera y estado según padrón, consentimientos | [Entrada y salida](docs/api/contratos-v1.md#autenticación-y-usuarios) |
| USR-04 | `PATCH` | `usuarios/me/preferencias/` | Editar preferencias propias | Carrera, estado, carreras extra, frecuencia, tipos y silencios | [Entrada y salida](docs/api/contratos-v1.md#autenticación-y-usuarios) |
| USR-05 | `POST` | `usuarios/me/credenciales/` | Agregar una credencial autodeclarada | `tipo`, `detalle`, `visible_para_empresas` | [Entrada y salida](docs/api/contratos-v1.md#autenticación-y-usuarios) |
| USR-06 | `DELETE` | `usuarios/me/credenciales/{id}/` | Eliminar una credencial autodeclarada propia | `id` de la credencial | [Entrada y salida](docs/api/contratos-v1.md#autenticación-y-usuarios) |
| USR-07 | `PUT` | `usuarios/me/credencial-publica/` | Activar o revocar la credencial pública | `activa` | [Entrada y salida](docs/api/contratos-v1.md#autenticación-y-usuarios) |
| USR-08 | `GET` | `usuarios/credenciales-publicas/{slug}/` | Leer una credencial pública activa | `slug` público | [Entrada y salida](docs/api/contratos-v1.md#autenticación-y-usuarios) |

#### Empresas · 4

| ID | Método | Ruta | Propósito | Parámetros relevantes | Contrato |
| --- | --- | --- | --- | --- | --- |
| EMP-01 | `POST` | `empresas/` | Registrar empresa y cuenta de reclutador | RUC, razón social, cuenta, contacto, logo y banner | [Entrada y salida](docs/api/contratos-v1.md#empresas) |
| EMP-02 | `GET` | `empresas/me/` | Leer la empresa vinculada | — | [Entrada y salida](docs/api/contratos-v1.md#empresas) |
| EMP-03 | `PATCH` | `empresas/me/` | Editar la empresa vinculada y sus imágenes | Ficha propia, contacto, redes, logo y banner | [Entrada y salida](docs/api/contratos-v1.md#empresas) |
| EMP-04 | `GET` | `empresas/me/dashboard/` | Consultar métricas de la empresa | — | [Entrada y salida](docs/api/contratos-v1.md#empresas) |

#### Convocatorias · 9

| ID | Método | Ruta | Propósito | Parámetros relevantes | Contrato |
| --- | --- | --- | --- | --- | --- |
| CON-01 | `GET` | `convocatorias/{id}/` | Leer una convocatoria visible | `id` de la convocatoria | [Entrada y salida](docs/api/contratos-v1.md#convocatorias) |
| CON-02 | `POST` | `convocatorias/` | Enviar una convocatoria válida | Tipo, título, ubicación, modalidad, vigencia, contacto, destino y requisitos por tipo | [Entrada y salida](docs/api/contratos-v1.md#convocatorias) |
| CON-03 | `PATCH` | `convocatorias/{id}/` | Corregir y reenviar una convocatoria propia | `id` y campos parciales de escritura | [Entrada y salida](docs/api/contratos-v1.md#convocatorias) |
| CON-04 | `POST` | `convocatorias/{id}/postulacion/` | Obtener el medio de postulación externo | `id` de la convocatoria | [Entrada y salida](docs/api/contratos-v1.md#convocatorias) |
| CON-05 | `PUT` | `convocatorias/{id}/guardado/` | Fijar el estado de guardado | `id`, `guardada` | [Entrada y salida](docs/api/contratos-v1.md#convocatorias) |
| CON-06 | `GET` | `convocatorias/guardadas/` | Listar convocatorias guardadas | — | [Entrada y salida](docs/api/contratos-v1.md#convocatorias) |
| CON-07 | `GET` | `convocatorias/historial/` | Listar convocatorias visitadas | — | [Entrada y salida](docs/api/contratos-v1.md#convocatorias) |
| CON-08 | `GET` | `convocatorias/{id}/edicion/` | Leer la convocatoria propia para edición | `id` de la convocatoria | [Entrada y salida](docs/api/contratos-v1.md#convocatorias) |
| CON-09 | `POST` | `convocatorias/transparencia/` | Evaluar transparencia sin guardar el borrador | `convocatoria_id` opcional y campos de transparencia | [Entrada y salida](docs/api/contratos-v1.md#convocatorias) |

#### Matching · 1

| ID | Método | Ruta | Propósito | Parámetros relevantes | Contrato |
| --- | --- | --- | --- | --- | --- |
| MAT-01 | `GET` | `matching/feed/` | Consultar recomendaciones de Matching | `tipo`, `orden` | [Entrada y salida](docs/api/contratos-v1.md#matching) |

#### Notificaciones · 2

| ID | Método | Ruta | Propósito | Parámetros relevantes | Contrato |
| --- | --- | --- | --- | --- | --- |
| NOT-01 | `GET` | `notificaciones/` | Consultar el buzón sin cambiar su lectura | `canal` | [Entrada y salida](docs/api/contratos-v1.md#notificaciones-y-taxonomía) |
| NOT-02 | `PATCH` | `notificaciones/lectura/` | Marcar avisos propios como leídos | `ids` opcional | [Entrada y salida](docs/api/contratos-v1.md#notificaciones-y-taxonomía) |

#### Taxonomía · 1

| ID | Método | Ruta | Propósito | Parámetros relevantes | Contrato |
| --- | --- | --- | --- | --- | --- |
| TAX-01 | `GET` | `taxonomia/` | Consultar el catálogo académico activo | — | [Entrada y salida](docs/api/contratos-v1.md#notificaciones-y-taxonomía) |

#### Core y moderación · 5

| ID | Método | Ruta | Propósito | Parámetros relevantes | Contrato |
| --- | --- | --- | --- | --- | --- |
| COR-01 | `GET` | `inicio/` | Obtener datos de portada | — | [Entrada y salida](docs/api/contratos-v1.md#core-y-administración) |
| COR-02 | `GET` | `admin/convocatorias/` | Listar convocatorias en revisión | `q`, `filtro`, `orden` | [Entrada y salida](docs/api/contratos-v1.md#core-y-administración) |
| COR-03 | `GET` | `admin/convocatorias/{id}/` | Abrir el detalle de moderación | `id` de la convocatoria | [Entrada y salida](docs/api/contratos-v1.md#core-y-administración) |
| COR-04 | `POST` | `admin/convocatorias/{id}/revision/` | Aplicar una decisión de moderación | `id`, `accion`, `comentario` | [Entrada y salida](docs/api/contratos-v1.md#core-y-administración) |
| COR-05 | `POST` | `admin/convocatorias/aprobacion-lote/` | Aprobar pendientes limpias en lote | `ids` | [Entrada y salida](docs/api/contratos-v1.md#core-y-administración) |

#### Integraciones · 1

| ID | Método | Ruta | Propósito | Parámetros relevantes | Contrato |
| --- | --- | --- | --- | --- | --- |
| INT-01 | `GET` | `integraciones/validar-dni/` | Validar un DNI contra el padrón | `dni` de ocho dígitos | [Entrada y salida](docs/api/contratos-v1.md#integraciones) |

### Ejemplo de trazabilidad · NOT-02

[![NOT-02 vincula escenario, request, controlador y aserciones](docs/diagrams/api/trazabilidad.svg#gh-light-mode-only)](docs/diagrams/api/trazabilidad.svg#gh-light-mode-only)
[![NOT-02 vincula escenario, request, controlador y aserciones](docs/diagrams/api/trazabilidad.svg#gh-dark-mode-only)](docs/diagrams/api/trazabilidad.svg#gh-dark-mode-only)

```gherkin
  Scenario: [NOT-02] Marcar como leída solo una notificación propia
    Given un usuario con una notificación propia y otra ajena, ambas sin leer
    When se envía PATCH /api/v1/notificaciones/lectura/ con el siguiente JSON
      """
      {"ids":[{{not_propia_id}},{{not_ajena_id}}]}
      """
    Then la respuesta tiene estado HTTP 200
    And el resultado informa exactamente una actualización y devuelve el nuevo contador
```

La solicitud de la colección usa autenticación Bearer y su script previo compone `{{cuerpo_bdd}}` a partir de ambos IDs. Estas son la petición y las aserciones del caso:

```http
PATCH {{base_url}}/api/v1/notificaciones/lectura/
Authorization: Bearer {{token_egresado}}
Accept: application/json
Content-Type: application/json

{"ids":[{{not_propia_id}},{{not_ajena_id}}]}
```

```javascript
pm.test("THEN HTTP 200", function () {
    pm.expect(pm.response.code).to.equal(200);
});

pm.test("THEN el resultado informa exactamente una actualización y devuelve el nuevo contador", function () {
    pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json");
    const data = pm.response.json().data;
    pm.expect(data.actualizadas).to.eql(1);
    pm.expect(data.sin_leer).to.be.a("number");
});
```

[Escenario Gherkin](docs/bdd/notificaciones/bandeja.feature) · [Colección Postman](docs/postman/notificaciones.postman_collection.json) · [Controlador](conecta_unsa/api/notificaciones.py#L29) · [Guía de ejecución](docs/postman/README.md)

<details>
<summary>Autenticación, privacidad y frontend en otro origen</summary>

- La API deriva el rol de la cuenta autenticada, aplica la allowlist administrativa y comprueba propiedad, estado y visibilidad. El flujo institucional exige procedencia Google, dominio, correo verificado, cuenta activa y CSRF. JWT usa HS256, acceso de 5 minutos y refresh de 7 días. Renovación rota y revoca el refresh anterior. Un access emitido conserva su vigencia hasta expirar. [Contrato de autenticación](docs/api/autenticacion-v1.md) · [Configuración](conecta_unsa/settings.py)
- Los tokens del frontend viven en memoria. El cliente comparte una renovación concurrente y limpia el estado al cerrar. La sesión institucional puede recanjearse tras recargar. CORS limita orígenes configurados. La credencial pública exige consentimiento, cuenta activa y slug vigente, omite DNI y correo privado e indica `noindex, nofollow`. [Cliente REST](frontend/api.js) · [Contrato de credenciales](docs/api/contratos-v1.md#autenticación-y-usuarios)
- Django sirve el shell en `/`. Las rutas por hash preservan navegación y accesos históricos redirigidos. El service worker conserva los recursos públicos de su lista y deja pasar API, autenticación, administración y medios. Para otro origen, configura `API_BASE` en `frontend/config.js`, y `FRONTEND_ORIGINS` y `FRONTEND_URL` en Django. [Montaje, PWA y sesión](frontend/README.md)

</details>

## 05. Pruebas y calidad del software

[![Estrategia global: políticas, fronteras, aceptación, navegador y análisis](docs/diagrams/calidad/estrategia.svg#gh-light-mode-only)](docs/diagrams/calidad/estrategia.svg#gh-light-mode-only)
[![Estrategia global: políticas, fronteras, aceptación, navegador y análisis](docs/diagrams/calidad/estrategia.svg#gh-dark-mode-only)](docs/diagrams/calidad/estrategia.svg#gh-dark-mode-only)

[![Pirámide de pruebas adaptada a las capas y herramientas del proyecto](docs/diagrams/calidad/piramide.svg#gh-light-mode-only)](docs/diagrams/calidad/piramide.svg#gh-light-mode-only)
[![Pirámide de pruebas adaptada a las capas y herramientas del proyecto](docs/diagrams/calidad/piramide.svg#gh-dark-mode-only)](docs/diagrams/calidad/piramide.svg#gh-dark-mode-only)

| Nivel | Evidencia verificable |
| --- | --- |
| Unitarias · pytest y unittest | `test_empresa_puede_publicar_solo_si_esta_activa` aísla la regla con objetos simples. La suite pytest también recoge `unittest.TestCase` y `django.test.TestCase`. [Regla de activación](apps/empresas/test_servicios_lab05.py#L12) · [Configuración pytest](pytest.ini) |
| Integración · Django y PostgreSQL | La prueba de rollback comprueba la persistencia al coordinar dos contextos. La suite de Matching verifica el peso de una credencial verificada con datos persistidos. [Rollback](apps/convocatorias/test_contratos.py#L30) · [Matching](apps/matching/tests.py#L113) |
| Fronteras y contrato · pytest/DRF | Valida imports, relaciones ORM, JWT, permisos, rutas montadas y correspondencia del inventario con OpenAPI. [Arquitectura](conecta_unsa/test_arquitectura.py) · [API](conecta_unsa/api/) |
| Aceptación · Gherkin, Postman y Newman | El validador comprueba correspondencia de casos. La prueba Newman ejecuta peticiones y aserciones con fixtures en PostgreSQL. [Validador](scripts/validar_bdd.py) · [Runner](conecta_unsa/api/test_postman.py) |
| Funcionales · Selenium | Ejercita los recorridos por rol y la SPA en otro origen. La comparación de paridad cubre móvil y escritorio. [E2E](functional_tests/test_frontend_api.py) · [Paridad](functional_tests/test_paridad_visual.py) |
| Calidad estática y dinámica | Coverage mide líneas y ramas. SonarQube analiza código, cobertura y duplicación. JMeter verifica carga básica y ZAP Baseline registra alertas pasivas. [Tareas](scripts/tasks.sh) · [Pipeline](Jenkinsfile) |

### TDD, BDD y mocking

TDD plantea una prueba que falla (**Red**), la implementación necesaria para que pase (**Green**) y el refinamiento con la prueba en verde (**Refactor**). BDD expresa el resultado que se espera observar en una interacción. La evidencia incluye ejemplos de ambas prácticas y regresiones junto con refactorizaciones. El orden de autoría de todas las pruebas del proyecto queda fuera de lo acreditado. [Pruebas de aplicación](apps/empresas/test_aplicacion_lab05.py) · [Especificaciones ejecutables](docs/bdd/) · [Refactorización histórica](docs/practicas/pr7/overleaf/README.md)

[![Ciclo Red, Green y Refactor aplicado al ejemplo de regresión de moderación](docs/diagrams/calidad/tdd.svg#gh-light-mode-only)](docs/diagrams/calidad/tdd.svg#gh-light-mode-only)
[![Ciclo Red, Green y Refactor aplicado al ejemplo de regresión de moderación](docs/diagrams/calidad/tdd.svg#gh-dark-mode-only)](docs/diagrams/calidad/tdd.svg#gh-dark-mode-only)

```python
repositorio = Mock()
repositorio.buscar_por_ruc.return_value = {"ruc": "20123456789"}

resultado = repositorio.buscar_por_ruc("20123456789")

self.assertEqual(resultado["ruc"], "20123456789")
repositorio.buscar_por_ruc.assert_called_once_with("20123456789")
```

El ejemplo configura la respuesta y verifica la interacción con un doble de prueba. La regresión de moderación utiliza `patch(..., side_effect=RuntimeError)` para provocar un fallo en el colaborador y comprobar la reversión contra la base real. [Ejemplo de `Mock`](apps/empresas/test_mocking_lab05.py) · [Ejemplo de `patch`](apps/convocatorias/test_contratos.py#L30)

[![Mocking de un colaborador y verificación de estado persistido](docs/diagrams/calidad/mocking.svg#gh-light-mode-only)](docs/diagrams/calidad/mocking.svg#gh-light-mode-only)
[![Mocking de un colaborador y verificación de estado persistido](docs/diagrams/calidad/mocking.svg#gh-dark-mode-only)](docs/diagrams/calidad/mocking.svg#gh-dark-mode-only)

### Resultados automatizados, cobertura y SonarQube

[![Resultados de la validación nativa de frontend único y aceptación Newman](docs/diagrams/calidad/resultados.svg#gh-light-mode-only)](docs/diagrams/calidad/resultados.svg#gh-light-mode-only)
[![Resultados de la validación nativa de frontend único y aceptación Newman](docs/diagrams/calidad/resultados.svg#gh-dark-mode-only)](docs/diagrams/calidad/resultados.svg#gh-dark-mode-only)

| Evidencia | Alcance y resultado |
| --- | --- |
| Bloque 13 · Frontend único | PostgreSQL **16.16** nativo. **203 pruebas** y **81 subpruebas** aprobadas en 271,48 s, con **12 pruebas en Chromium** y **38 pares visuales**. Newman aprobó **76 solicitudes y 152 aserciones**. [Suite](docs/evidencias/practica-08/bloque-13/resultados.json) · [Newman](docs/evidencias/practica-08/bloque-13/newman.json) |
| Bloque 11 · Docker en Windows | Revisión anterior al retiro de vistas de negocio. **238 pruebas** y **43 subpruebas** aprobadas. Newman, por separado, **78 solicitudes y 156 aserciones**. [Registro](docs/evidencias/practica-08/bloque-11/resultados.json) |
| Bloque 6 · Coverage | Cobertura combinada de líneas y ramas **84 %** en `apps` y **81 %** con `conecta_unsa` incluido. Son dos alcances del mismo bloque histórico. [Validación](docs/evidencias/practica-08/validacion-y-trazabilidad.md#validación-reproducida) |
| Práctica 07 · SonarQube | Exportaciones históricas registran **103** issues antes y **46** después de las refactorizaciones. [Antes](docs/practicas/pr7/overleaf/reportes/issues_sonarqube_antes.json) · [Después](docs/practicas/pr7/overleaf/reportes/issues_sonarqube_despues_final.json) |
| SonarQube · Informe de exposición | El informe registra un análisis con **Quality Gate OK**, **86,7 % de cobertura nueva** y **0 % de duplicación nueva**. Esa referencia documental carece de vínculo de ejecución que permita asociarla con certeza al SHA final. [Informe](docs/evidencias/practica-08/informe-estudio-exposicion.md#resultados-registrados) |

[![Cobertura del Bloque 6 por alcance de código](docs/diagrams/calidad/cobertura.svg#gh-light-mode-only)](docs/diagrams/calidad/cobertura.svg#gh-light-mode-only)
[![Cobertura del Bloque 6 por alcance de código](docs/diagrams/calidad/cobertura.svg#gh-dark-mode-only)](docs/diagrams/calidad/cobertura.svg#gh-dark-mode-only)

[![Métricas históricas de SonarQube con fuentes y alcances separados](docs/diagrams/calidad/sonarqube.svg#gh-light-mode-only)](docs/diagrams/calidad/sonarqube.svg#gh-light-mode-only)
[![Métricas históricas de SonarQube con fuentes y alcances separados](docs/diagrams/calidad/sonarqube.svg#gh-dark-mode-only)](docs/diagrams/calidad/sonarqube.svg#gh-dark-mode-only)

### Rendimiento · JMeter

El plan actual envía 50 peticiones a `GET /api/v1/inicio/` con cinco usuarios virtuales, diez iteraciones por usuario y subida de dos segundos. Aserta HTTP 200 y un máximo de 5.000 ms por muestra. El verificador revisa el JTL y exige al menos 50 muestras válidas. Se trata de una carga básica sobre un endpoint de la instancia temporal. La capacidad de producción y la carga sostenida requieren otros ensayos. [Plan JMX](tests/performance/api-baseline.jmx) · [Verificador](scripts/verify_jmeter.py)

[![Rendimiento JMeter 11: promedio, mediana, mínimo, máximo, errores y caudal](docs/diagrams/calidad/jmeter.svg#gh-light-mode-only)](docs/diagrams/calidad/jmeter.svg#gh-light-mode-only)
[![Rendimiento JMeter 11: promedio, mediana, mínimo, máximo, errores y caudal](docs/diagrams/calidad/jmeter.svg#gh-dark-mode-only)](docs/diagrams/calidad/jmeter.svg#gh-dark-mode-only)

| Build · JSON `Total` | Muestras | Errores | Media ms | Mediana ms | Mín.–máx. ms | Solicitudes/s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [#7](archive/tmp/jmeter-report-7/statistics.json) | 150 | 100 | 14,43 | 6 | 1–435 | 98,62 |
| [#8](archive/tmp/jmeter-report-8/statistics.json) | 50 | 0 | 66,60 | 65,5 | 32–93 | 24,21 |
| [#9](archive/tmp/jmeter-report-9/statistics.json) | 50 | 0 | 65,86 | 66 | 37–108 | 24,95 |
| [#10](archive/tmp/jmeter-report-10/statistics.json) | 50 | 0 | 62,88 | 62 | 41–80 | 24,10 |
| [#11](archive/tmp/jmeter-report-11/statistics.json) | 50 | 0 | 66,94 | 66 | 35–92 | 23,84 |

El total del #7 agrega tres etiquetas con 50 muestras cada una, dos con 50 errores. Por su composición y las ejecuciones fallidas, se deja fuera de la comparación de latencias #8–#11. Los informes comparten commit de archivado `main@e6f5162`. Los JSON no incluyen el SHA de checkout de cada build. [JTL #7](archive/tmp/jmeter-7.jtl) · [JTL #11](archive/tmp/jmeter-11.jtl) · [HTML #11](archive/tmp/jmeter-report-11/index.html)

[![Comparación de la latencia media y el máximo de los builds 8 a 11](docs/diagrams/calidad/comparacion-jmeter.svg#gh-light-mode-only)](docs/diagrams/calidad/comparacion-jmeter.svg#gh-light-mode-only)
[![Comparación de la latencia media y el máximo de los builds 8 a 11](docs/diagrams/calidad/comparacion-jmeter.svg#gh-dark-mode-only)](docs/diagrams/calidad/comparacion-jmeter.svg#gh-dark-mode-only)

### Seguridad dinámica · OWASP ZAP Baseline

[![ZAP 11: tipos de alerta y ocurrencias por nivel](docs/diagrams/calidad/zap.svg#gh-light-mode-only)](docs/diagrams/calidad/zap.svg#gh-light-mode-only)
[![ZAP 11: tipos de alerta y ocurrencias por nivel](docs/diagrams/calidad/zap.svg#gh-dark-mode-only)](docs/diagrams/calidad/zap.svg#gh-dark-mode-only)

| Build · JSON | Alto tipos / ocurrencias | Medio tipos / ocurrencias | Bajo tipos / ocurrencias | Informativo tipos / ocurrencias |
| --- | ---: | ---: | ---: | ---: |
| [#9](archive/tmp/zap-9.json) | 0 / 0 | 2 / 4 | 4 / 16 | 2 / 7 |
| [#10](archive/tmp/zap-10.json) | 0 / 0 | 2 / 4 | 4 / 16 | 2 / 6 |
| [#11](archive/tmp/zap-11.json) | 0 / 0 | 2 / 4 | 4 / 16 | 2 / 7 |

En el **#11**, faltó la cabecera **Content-Security-Policy** en tres ocurrencias y **Subresource Integrity** se reportó en una. CSP delimita fuentes autorizadas de contenido. SRI permite verificar el contenido servido por una dependencia externa contra un hash esperado. Entre los hallazgos bajos aparecen COEP, CORP, Permissions-Policy y exposición de versión en la cabecera Server. Los informativos corresponden al comportamiento de caché observado. [Informe ZAP #11 JSON](archive/tmp/zap-11.json) · [Informe HTML](archive/tmp/zap-11.html)

ZAP Baseline recorre la instancia temporal y analiza pasivamente las respuestas descubiertas. Los hallazgos describen esa superficie observada. El conteo de tipos agrupa reglas distintas y el de ocurrencias suma sus instancias. El pipeline usa `-I` para que las advertencias del baseline no provoquen fallo por sí solas. [Etapa de ZAP](Jenkinsfile#L161)

## 06. Integración y despliegue continuo

[![Pipeline completo en el orden declarado en Jenkinsfile, con publicación y limpieza final](docs/diagrams/cicd/pipeline.svg#gh-light-mode-only)](docs/diagrams/cicd/pipeline.svg#gh-light-mode-only)
[![Pipeline completo en el orden declarado en Jenkinsfile, con publicación y limpieza final](docs/diagrams/cicd/pipeline.svg#gh-dark-mode-only)](docs/diagrams/cicd/pipeline.svg#gh-dark-mode-only)

| Orden | Etapa declarada | Trabajo |
| --- | --- | --- |
| 1 | Checkout | `checkout scm` obtiene la revisión configurada por el job. |
| 2 | Construccion | Construye la imagen Docker etiquetada por número de build. |
| 3 | Base de datos | Crea PostgreSQL 16.16 temporal y espera `pg_isready`. |
| 4 | Pruebas unitarias, API y Newman | Ejecuta `test-bdd` y `test-apps`. La suite de aplicaciones incluye REST y el runner Newman. |
| 5 | Pruebas funcionales | Ejecuta Selenium en el contenedor de pruebas. |
| 6 | Cobertura | Genera `coverage.xml` e informe HTML. |
| 7 | Aplicacion para pruebas dinamicas | Migra la base, inicia Django en red CI y espera HTTP 200 de portada REST. |
| 8 | Rendimiento (JMeter) | Ejecuta JMX, genera JTL/HTML y verifica las muestras. |
| 9 | Seguridad dinamica (OWASP ZAP) | Ejecuta Baseline y copia JSON/HTML desde un volumen de informes temporal. |
| 10 | SonarQube | SonarScanner envía análisis junto con cobertura e informes JUnit. |
| 11 | Quality Gate | Espera hasta diez minutos y aborta ante fallo. |
| 12 | Despliegue local (Docker) | Prepara base y estáticos, sustituye la aplicación de demostración y comprueba la API. |
| `post` | Limpieza y evidencias | Limpia aplicación, base, volumen ZAP e imagen temporales. Publica JUnit y archiva artefactos JMeter/ZAP disponibles. |

[Jenkinsfile vigente](Jenkinsfile) · [SonarQube](sonar-project.properties) · [Diagrama anterior de Jenkins](docs/diagrams/jenkins.svg)

### GitHub, construcción y entorno de pruebas

[![GitHub entrega la revisión al job configurado de Jenkins](docs/diagrams/cicd/github-jenkins.svg#gh-light-mode-only)](docs/diagrams/cicd/github-jenkins.svg#gh-light-mode-only)
[![GitHub entrega la revisión al job configurado de Jenkins](docs/diagrams/cicd/github-jenkins.svg#gh-dark-mode-only)](docs/diagrams/cicd/github-jenkins.svg#gh-dark-mode-only)

[![Construcción Docker por etapas con Node, Newman, Python y Chromium](docs/diagrams/cicd/imagen-docker.svg#gh-light-mode-only)](docs/diagrams/cicd/imagen-docker.svg#gh-light-mode-only)
[![Construcción Docker por etapas con Node, Newman, Python y Chromium](docs/diagrams/cicd/imagen-docker.svg#gh-dark-mode-only)](docs/diagrams/cicd/imagen-docker.svg#gh-dark-mode-only)

La selección SCM pertenece al job. El Jenkinsfile versiona el checkout y las etapas, y el disparo automático por un evento depende de la configuración del job o su webhook. El Dockerfile construye Newman con el lockfile en una etapa Node. La etapa Python instala los requisitos, Chromium y su driver, e incorpora Newman y el código. [Dockerfile](Dockerfile) · [Configuración SCM y revisión](Jenkinsfile#L38) · [Validación de integración](docs/evidencias/practica-08/validacion-ci.md)

[![Red CI y recursos temporales por build](docs/diagrams/cicd/infra-pruebas.svg#gh-light-mode-only)](docs/diagrams/cicd/infra-pruebas.svg#gh-light-mode-only)
[![Red CI y recursos temporales por build](docs/diagrams/cicd/infra-pruebas.svg#gh-dark-mode-only)](docs/diagrams/cicd/infra-pruebas.svg#gh-dark-mode-only)

Los ejecutores montan el workspace de Jenkins y comparten la red CI. La aplicación de análisis dinámico usa `DEBUG=False` y desactiva la redirección HTTPS dentro de la red aislada de CI, que carece de proxy TLS. PostgreSQL temporal, pruebas y despliegue tienen responsabilidades distintas. [Arranque temporal](Jenkinsfile#L96) · [Tareas de verificación](scripts/tasks.sh)

### Calidad, entrega local y persistencia

[![Salidas de pytest, Selenium, Coverage, JMeter, ZAP y SonarScanner](docs/diagrams/cicd/herramientas.svg#gh-light-mode-only)](docs/diagrams/cicd/herramientas.svg#gh-light-mode-only)
[![Salidas de pytest, Selenium, Coverage, JMeter, ZAP y SonarScanner](docs/diagrams/cicd/herramientas.svg#gh-dark-mode-only)](docs/diagrams/cicd/herramientas.svg#gh-dark-mode-only)

[![Quality Gate habilita el despliegue con estado OK y detiene el avance ante fallo o timeout](docs/diagrams/cicd/quality-gate.svg#gh-light-mode-only)](docs/diagrams/cicd/quality-gate.svg#gh-light-mode-only)
[![Quality Gate habilita el despliegue con estado OK y detiene el avance ante fallo o timeout](docs/diagrams/cicd/quality-gate.svg#gh-dark-mode-only)](docs/diagrams/cicd/quality-gate.svg#gh-dark-mode-only)

El despliegue de demo publica `127.0.0.1:8001 → 8000` y queda accesible en [localhost:8001](http://localhost:8001/) desde el host Docker. Prepara migraciones y datos demo, ejecuta `collectstatic` e inicia Gunicorn. Conserva volúmenes de PostgreSQL, medios y estáticos. Compose de desarrollo usa por defecto el puerto **8000** y recarga de código. La configuración versionada para Railway, con Railpack, migraciones y Gunicorn, pertenece a otro entorno y requiere secretos, estáticos y medios persistentes según su configuración. [Etapa de despliegue](Jenkinsfile#L227) · [Compose](docker-compose.yml) · [Railway](railway.json) · [Producción](A-PRODUCCION.md)

[![Backend y PostgreSQL de demo en una red Docker persistente](docs/diagrams/cicd/despliegue.svg#gh-light-mode-only)](docs/diagrams/cicd/despliegue.svg#gh-light-mode-only)
[![Backend y PostgreSQL de demo en una red Docker persistente](docs/diagrams/cicd/despliegue.svg#gh-dark-mode-only)](docs/diagrams/cicd/despliegue.svg#gh-dark-mode-only)

[![Volúmenes de PostgreSQL, medios y estáticos conservados entre builds](docs/diagrams/cicd/volumenes.svg#gh-light-mode-only)](docs/diagrams/cicd/volumenes.svg#gh-light-mode-only)
[![Volúmenes de PostgreSQL, medios y estáticos conservados entre builds](docs/diagrams/cicd/volumenes.svg#gh-dark-mode-only)](docs/diagrams/cicd/volumenes.svg#gh-dark-mode-only)

<details>
<summary>Configuración del job y alcance de las evidencias</summary>

La red Docker y el montaje del workspace dependen de la instalación Jenkins/SonarQube. Quality Gate requiere el servidor configurado y la notificación de SonarQube a Jenkins. La etapa local recibe tres credenciales Secret text para el secreto Django, la contraseña PostgreSQL y el acceso de demo. La contraseña de base debe ser compatible con `DATABASE_URL` y permanecer estable mientras se conserve el volumen. Las variables se inyectan desde Jenkins. [Configuración de CI](docs/evidencias/practica-08/validacion-ci.md) · [Orquestación](Jenkinsfile)

| Evidencia | Alcance comprobable |
| --- | --- |
| JMeter #7–#11 y ZAP #9–#11 | Verificables en los JSON archivados en [`main@e6f5162`](https://github.com/Cristhianepcc/conecta-unsa/tree/e6f51628f7ed81f856df3fee09fb2afa589edd92/archive/tmp). Cada informe acredita el resultado de su herramienta. |
| Estado global del job | El informe de exposición registra un #10 verde anterior a la incorporación del despliegue local. El estado global de #11, el SHA de checkout y las capturas de Jenkins y SonarQube de la ejecución final carecen de evidencia verificable en el repositorio. |
| Disparo, Quality Gate y entrega final | El código del pipeline configura los pasos de calidad y despliegue. El registro disponible deja pendientes la entrega del webhook GitHub y una corrida del job que demuestre el Gate y el stage de despliegue en el mismo SHA. |

[Informe de estudio y evidencias](docs/evidencias/practica-08/informe-estudio-exposicion.md) · [Despliegue local versionado](Jenkinsfile#L227) · [Configuración de despliegue](deploy.md) · [Auditoría documental del Bloque 12](docs/evidencias/practica-08/bloque-12/auditoria.md)

</details>
