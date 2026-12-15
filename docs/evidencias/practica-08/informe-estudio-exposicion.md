# Informe de estudio y guía de exposición

## Conecta UNSA: evolución del proyecto y pipeline CI/CD

- **Curso:** Ingeniería de Software II
- **Evaluación:** Parcial 3 — Proyecto final 2026-B
- **Fecha de preparación:** 13 de diciembre de 2026
- **Rama revisada:** `development`
- **Último commit revisado:** `5083f08` — `feat: agregar despliegue local con Docker al pipeline Jenkins`

> Este informe describe el estado del repositorio y las validaciones registradas al prepararlo. No sustituye las capturas del tablero, la ejecución final de Jenkins ni las evidencias que el equipo debe obtener en sus propios servidores. En particular, el build #10 es anterior a la nueva etapa de despliegue local; esa etapa todavía debe comprobarse en Jenkins.

## 1. Resumen ejecutivo

Conecta UNSA es una aplicación web para centralizar oportunidades laborales de la Universidad Nacional de San Agustín. Estudiantes y egresados consultan convocatorias y recomendaciones, administran sus preferencias y credenciales, y pueden compartirlas con consentimiento. Las empresas registran perfiles y publican oportunidades. La Bolsa de Trabajo modera las publicaciones y puede difundir avisos.

El proyecto evolucionó desde una aplicación Django con vistas de negocio integradas hacia un **monolito modular** con backend Django, API REST v1 y un frontend estático desacoplado de los adaptadores HTTP de Django. Los módulos mantienen responsabilidades de negocio diferenciadas, contratos y reglas propias, pero se construyen y despliegan como una sola aplicación.

El trabajo de CI/CD automatiza construcción, pruebas, análisis estático, pruebas dinámicas y, tras aprobar SonarQube Quality Gate, un despliegue Docker local. La nueva etapa publica la aplicación solo en `http://localhost:8001/`, conserva los datos en volúmenes y utiliza cuentas de demostración. No es una publicación en Internet ni una configuración de producción.

**Conclusión principal:** el pipeline incluye ahora una ruta de entrega automática por Docker. La suite, el análisis de calidad y una prueba de integración aislada del despliegue tuvieron resultados favorables; falta ejecutar el Jenkinsfile actualizado en Jenkins y conservar evidencia de ese build.

## 2. Propósito, usuarios y funcionalidades

### Problema y objetivo

La plataforma organiza en un punto común las oportunidades laborales vinculadas a la comunidad universitaria. Busca que el talento encuentre ofertas pertinentes y que las empresas y el equipo de la Bolsa de Trabajo cuenten con flujos diferenciados para publicar, revisar y difundir información.

La selección final ocurre en el medio de postulación indicado por la empresa. La plataforma recomienda y organiza oportunidades; no debe presentarse como el sistema que contrata o decide la selección laboral.

### Actores y capacidades

| Actor | Capacidades representativas |
| --- | --- |
| Estudiante o egresado | Completar el perfil y preferencias, consultar el feed de recomendaciones, revisar convocatorias, guardarlas y gestionar credenciales según su consentimiento. |
| Reclutador | Registrar y administrar su empresa, publicar o corregir convocatorias propias y consultar métricas de su panel. |
| Moderador de la Bolsa de Trabajo | Consultar convocatorias en revisión, aprobar u observarlas y difundir avisos. |
| Visitante | Consultar la portada y las convocatorias visibles. |

### Módulos de negocio

| Contexto | Responsabilidad |
| --- | --- |
| `usuarios` | Identidad, roles, perfiles, preferencias, consentimiento y credenciales. |
| `empresas` | Empresa, activación, perfil y relación con reclutadores. |
| `convocatorias` | Publicación, vigencia, transparencia, interacciones, destino de postulación y moderación. |
| `matching` | Elegibilidad, afinidad y recomendaciones a partir de datos publicados por otros contextos. |
| `taxonomia` | Áreas, facultades, carreras y grupos académicos. |
| `core` | Configuración operativa, parámetros y reglas compartidas. |
| `notificaciones` | Buzón, lectura, comunicados y avisos. |
| `integraciones` | Adaptador al padrón institucional; los datos de demostración no representan una integración institucional real. |

El Context Map y la explicación por módulo están en el [README](../../../README.md#ddd-en-el-código) y en [docs/architecture/context-map.md](../../architecture/context-map.md).

## 3. Arquitectura y tecnologías

### Arquitectura

- **Estilo de despliegue:** monolito modular. Las aplicaciones de negocio comparten proceso Django y base de datos; no son microservicios.
- **Backend:** Python 3.13, Django 6, Django REST Framework y Gunicorn en el contenedor de despliegue.
- **Persistencia:** PostgreSQL 16.
- **Frontend:** HTML, CSS y JavaScript estáticos; consume operaciones REST bajo `/api/v1/`.
- **Contrato HTTP:** OpenAPI 3.0.3, documentación con Swagger UI y colecciones Postman ejecutables con Newman.
- **Contenedores:** Docker para reproducir construcción, base de datos, pruebas y despliegue local.
- **Automatización:** Jenkins, SonarQube, pytest, Selenium, Newman, JMeter y OWASP ZAP.

En una exposición conviene diferenciar **modularidad** de **microservicios**: aquí hay límites de negocio y contratos entre módulos, pero un solo backend desplegable. La separación del frontend permite cambiar la presentación sin convertir automáticamente cada contexto en un servicio distribuido.

### Tecnologías en detalle y flujo de API

| Tecnología o concepto | Papel en Conecta UNSA | Cómo explicarlo |
| --- | --- | --- |
| **HTML, CSS y JavaScript** | Presentación del navegador organizada en módulos; las pantallas consultan el backend con `fetch`. | El navegador presenta los flujos y consume datos de la API; las reglas de negocio y los permisos permanecen en el servidor. |
| **Tailwind CSS, Alpine.js, Lucide e Inter** | Estilos y recursos de interfaz; QR se genera con `qrcode-generator`. | Son herramientas del frontend, no reemplazan la API ni el framework del servidor. Algunos recursos de presentación se obtienen de CDN. |
| **Python y Django** | Runtime y framework web; gestiona configuración, rutas, sesiones, administración y ciclo de vida de la aplicación. | Django es la base del backend y el marco de las apps modulares. |
| **Django REST Framework (DRF)** | Adaptadores HTTP, vistas REST, serializadores, validación y permisos de la API v1. | REST es el estilo de interacción; DRF es la biblioteca que implementa sus endpoints en Django. |
| **JSON sobre HTTP** | Formato de intercambio de datos entre frontend y API. Las operaciones se ubican bajo `/api/v1/`. | `GET` consulta; `POST` crea o ejecuta una acción; `PUT` establece un estado; `PATCH` modifica campos enviados; `DELETE` elimina el recurso permitido. |
| **JWT y Simple JWT** | Autenticación de las operaciones privadas con `Authorization: Bearer <access>`. Incluye acceso y refresh; el refresh rota y se revoca al usarlo. | El cliente no elige su rol: el servidor obtiene identidad y autorización de la cuenta. El frontend conserva los tokens en memoria de la pestaña. |
| **Google allauth** | Inicio de sesión institucional mediante Google Workspace; la API canjea una sesión Django verificada con protección CSRF. | Es una integración de identidad distinta del JWT que luego usa la API. No se usa en la cuenta demo del despliegue local. |
| **Django ORM y PostgreSQL** | El ORM traduce operaciones de persistencia y migraciones; PostgreSQL conserva los datos y aplica restricciones. `pg_trgm` apoya búsquedas de títulos similares. | El acceso a datos se hace desde el backend; no se conecta directamente el navegador a PostgreSQL. |
| **OpenAPI 3.0.3, drf-spectacular y Swagger UI** | Generan/publican el contrato de endpoints, parámetros, esquemas, seguridad y respuestas; Swagger permite explorarlo. | OpenAPI es el formato del contrato; drf-spectacular lo produce desde el proyecto y Swagger UI lo presenta. |
| **Postman, Newman y Gherkin** | Postman organiza requests y aserciones; Newman las ejecuta sin interfaz gráfica; Gherkin expresa escenarios Given/When/Then. | Documentar una API no basta: las colecciones verifican respuestas y reglas mediante requests reproducibles. |
| **pytest, pytest-django y Coverage.py** | Pruebas unitarias/de integración y medición de cobertura; producen XML para Jenkins/SonarQube. | pytest ejecuta tests, pytest-django los integra con Django y Coverage.py mide código cubierto. |
| **Selenium y Chromium** | Automatizan recorridos de interfaz en navegador, incluido en la imagen de herramientas del proyecto. | Prueban el comportamiento visible del sistema, complementando las pruebas directas de API. |
| **Docker y Docker Compose** | Docker empaqueta/ejecuta imágenes y contenedores; Compose coordina el entorno de desarrollo local. Jenkins ejecuta contenedores aislados para CI y contenedores separados para el despliegue persistente. | Una imagen es el paquete ejecutable; un contenedor es una instancia en ejecución. Un volumen conserva datos al recrear contenedores. |
| **Jenkins** | Orquesta checkout, construcción, pruebas, análisis, Quality Gate y despliegue desde el `Jenkinsfile`. | Jenkins controla el orden y bloquea la entrega si falla una etapa previa o el Gate. |
| **SonarQube / SonarScanner** | El scanner envía el código e informes a SonarQube; Jenkins consulta el resultado Quality Gate. | El análisis estático no ejecuta la aplicación para probar funcionalidades; sus métricas se complementan con los tests. |
| **JMeter y OWASP ZAP** | JMeter hace una prueba de carga acotada; ZAP Baseline realiza análisis pasivo del servicio temporal. | Son comprobaciones automatizadas y acotadas, no certificación de capacidad ni auditoría completa de seguridad. |
| **Gunicorn y WhiteNoise** | Gunicorn sirve Django en el despliegue Docker; WhiteNoise sirve archivos estáticos desde la aplicación. | Gunicorn es el servidor WSGI de la instancia desplegada; no es el servidor de desarrollo `runserver`. |
| **Resend y backend de correo Django** | Resend está disponible como proveedor de correo; el entorno local/demostración puede escribir el correo en consola. | El email no es requisito para ejecutar el flujo demo del pipeline. |

Las versiones fijadas en `requirements.txt` incluyen Django 6.0.6, DRF 3.17.2, Simple JWT 5.5.1, drf-spectacular 0.30.0, pytest 9.1.0, pytest-django 4.12.0, Coverage.py 7.6.10 y Selenium 4.26.0. Newman está fijado en `scripts/postman/package.json` como 6.2.3. Es preferible mencionar estas versiones solo si se pregunta por reproducibilidad; la fuente de verdad son esos manifiestos.

**Flujo típico de una operación protegida:**

1. El usuario inicia sesión y obtiene un access token y un refresh token. En la demostración local se usa una cuenta sintética; el flujo institucional usa Google/allauth.
2. El frontend envía una petición HTTP a `/api/v1/...`, con `Accept: application/json` y, si es privada, `Authorization: Bearer <access>`.
3. DRF valida formato y campos con serializadores; autenticación, permisos y caso de uso verifican actor, propiedad y reglas de negocio.
4. El caso de uso consulta o actualiza PostgreSQL mediante Django ORM. Una operación que requiere consistencia entre escrituras utiliza una transacción.
5. La API responde JSON con `data` y el código HTTP pertinente, o con un error estructurado. El frontend actualiza la pantalla.
6. OpenAPI documenta el contrato; Postman/Newman lo prueba y Jenkins publica los informes.

**Integraciones que no deben confundirse con la API interna:** Google Workspace es proveedor de identidad, Resend puede enviar correo y el padrón institucional se representa mediante un adaptador. El DNI de prueba compartido previamente y las credenciales OAuth no se requieren para el despliegue demo y no se deben incluir en el repositorio ni en las diapositivas. La configuración Railway presente en el proyecto es una alternativa de despliegue; el stage agregado al Jenkinsfile entrega a Docker local.

### DDD y límites entre módulos

Cada contexto posee reglas y datos de su responsabilidad. Los consumidores usan funciones, identificadores y proyecciones publicados por el propietario; la composición coordina operaciones que cruzan contextos. Por ejemplo, Matching calcula resultados a partir de proyecciones de talento y convocatorias, mientras Convocatorias conserva sus decisiones de publicación y moderación.

El código aplica servicios de aplicación, adaptadores REST, DTO de lectura, políticas de dominio y consultas encapsuladas. Las pruebas de arquitectura comprueban restricciones de importación y límites seleccionados. Debe describirse como una evolución hacia DDD/Clean Architecture, no como una separación perfecta: el README reconoce que algunas aplicaciones aún acceden directamente a su ORM y a adaptadores concretos.

### API REST

Las rutas de negocio se agrupan bajo `/api/v1/`; los endpoints usan métodos HTTP, autenticación/permisos y esquemas documentados. Algunos ejemplos:

| Operación | Ejemplo | Uso |
| --- | --- | --- |
| Portada | `GET /api/v1/inicio/` | Consultar datos iniciales de la aplicación. |
| Feed | `GET /api/v1/matching/feed/` | Obtener recomendaciones para el actor autenticado. |
| Convocatorias | `GET /api/v1/convocatorias/{id}/` | Consultar una convocatoria visible. |
| Registro empresarial | `POST /api/v1/empresas/` | Registrar una empresa y su cuenta de reclutador. |
| Moderación | `POST /api/v1/admin/convocatorias/{id}/revision/` | Aplicar una decisión administrativa autorizada. |

La API devuelve respuestas y errores con formatos definidos; las escrituras validan campos, propiedad, rol y reglas de negocio. La especificación completa y los esquemas se pueden mostrar en `/api/v1/swagger/` y en [docs/openapi.yaml](../../openapi.yaml). El inventario funcional está en el [README](../../../README.md#inventario-de-operaciones).

## 4. Pruebas y análisis de calidad

| Nivel | Herramienta o mecanismo | Qué aporta |
| --- | --- | --- |
| Unitario e integración | pytest/Django y PostgreSQL | Reglas de dominio, casos de uso, persistencia, permisos, API y flujos transaccionales. |
| Arquitectura | pruebas del proyecto | Comprueban límites de importación, ciclos y uso de contratos en áreas seleccionadas. |
| BDD y API | Gherkin, Postman y Newman | Relacionan escenarios GIVEN/WHEN/THEN con requests y aserciones HTTP/de negocio. |
| Funcional | Selenium | Recorre flujos de la interfaz y verifica interacciones en navegador. |
| Cobertura | Coverage.py | Produce `coverage.xml` para su publicación y consumo por SonarQube. |
| Estático | SonarScanner y SonarQube | Analiza código, informes JUnit y cobertura; el Quality Gate bloquea la entrega si falla. |
| Rendimiento | JMeter | Envía una carga acotada al servicio temporal y verifica respuestas HTTP y un límite de tiempo. |
| Seguridad dinámica | OWASP ZAP Baseline | Ejecuta análisis pasivo del servicio temporal; no equivale a una auditoría de penetración ni a un análisis activo. |

### Resultados registrados

- La ejecución local registrada de `make test` pasó **210 pruebas y omitió 1**. El resultado depende del código y entorno validados entonces; repetirlo sobre el commit que se expondrá.
- El último análisis SonarQube registrado obtuvo **Quality Gate OK**, sin violaciones nuevas, **86,7 % de cobertura de código nuevo** y **0 % de duplicación nueva**. Esos valores corresponden al análisis registrado, no prueban por sí solos que Jenkins haya procesado el commit de despliegue.
- Se probó el flujo de despliegue con recursos Docker desechables: construcción de imagen, PostgreSQL, migraciones y datos demo, `collectstatic`, Gunicorn y respuestas HTTP 200 para frontend y API. Los recursos temporales se retiraron al terminar.
- El build Jenkins #10 terminó en verde antes de que se añadiera el stage de despliegue local. No debe mostrarse como evidencia de ese stage nuevo.

## 5. Pipeline Jenkins implementado

El pipeline está declarado en el [Jenkinsfile](../../../Jenkinsfile); el [diagrama](../../diagrams/jenkins.svg) resume el flujo.

| Orden | Etapa | Trabajo y criterio de avance |
| --- | --- | --- |
| 1 | Checkout | Obtiene la revisión del repositorio seleccionada por el job (`checkout scm`). |
| 2 | Construcción | Construye la imagen Docker del proyecto y sus dependencias. |
| 3 | Base de datos | Inicia PostgreSQL temporal por ejecución y espera a que responda `pg_isready`. |
| 4 | Pruebas unitarias, API y Newman | Ejecuta validaciones Django/BDD y las colecciones de aceptación. |
| 5 | Pruebas funcionales | Ejecuta los recorridos Selenium automatizados. |
| 6 | Cobertura | Genera el informe de cobertura utilizado en el análisis. |
| 7 | Aplicación para pruebas dinámicas | Migra la base aislada e inicia la aplicación temporal para herramientas de prueba. |
| 8 | Rendimiento (JMeter) | Ejecuta el plan versionado y valida el resultado mediante `scripts/verify_jmeter.py`. |
| 9 | Seguridad dinámica (OWASP ZAP) | Ejecuta ZAP Baseline y conserva informes JSON/HTML como artefactos del build. |
| 10 | SonarQube | Envía el análisis, cobertura e informes a la instancia configurada en Jenkins. |
| 11 | Quality Gate | Espera hasta diez minutos la notificación de SonarQube y aborta si el Gate falla. |
| 12 | Despliegue local (Docker) | Solo tras superar el Gate, actualiza el contenedor persistente y comprueba la API. |
| `post` | Publicación y limpieza | Publica JUnit y artefactos JMeter/ZAP y elimina los contenedores/recursos temporales de pruebas. |

Las etapas de análisis usan la aplicación temporal y su base aislada. El despliegue final usa contenedores y volúmenes separados; la limpieza de `post` no debe borrar esos datos persistentes.

### Despliegue final: alcance y seguridad

- La aplicación se publica en `http://localhost:8001/`, mapeando el puerto en `127.0.0.1`; desde otra computadora no queda expuesta por ese mapeo.
- El contenedor de aplicación y PostgreSQL permanecen ejecutándose con política de reinicio. PostgreSQL, medios y estáticos utilizan volúmenes Docker persistentes.
- Usa cuentas sintéticas de demostración y no depende del login de Google. No se debe incorporar al informe ni al repositorio ningún valor real de secreto.
- Jenkins requiere credenciales **Secret text** con los IDs `conecta-local-secret-key`, `conecta-local-db-password` y `conecta-local-demo-password`. El pipeline las inyecta al ejecutar el stage; el expositor no necesita revelar sus valores.
- Es un despliegue didáctico local, no una configuración para producción. No ofrece dominio público, TLS terminado, respaldos ni controles de operación de producción.

Para una próxima sesión, iniciar Jenkins y SonarQube con el Compose del equipo, ejecutar **Build Now** y revisar que pase el nuevo stage. El Compose de Jenkins/SonarQube es distinto al [Compose del proyecto](../../../docker-compose.yml).

## 6. Correspondencia con la rúbrica

La columna “estado” separa la implementación observable del requisito de evidencia. No asigna puntaje definitivo: la calificación depende de que el profesor pueda comprobar la ejecución y los artefactos solicitados.

| Criterio | Implementación comprobable en el proyecto | Evidencia o brecha antes de la exposición |
| --- | --- | --- |
| 1. Repositorio y README | Repositorio con documentación estructurada, arquitectura, módulos, API, automatización y diagramas. Existen `development`, `main` y ramas temáticas/features. | La rúbrica nombra `master`; el repositorio usa `main`. Confirmar si el docente acepta `main` como rama principal equivalente. Mostrar ramas/PR y README. |
| 2. Pipeline CI/CD y eventos | Pipeline declarativo versionado en Jenkinsfile. | El Jenkinsfile no declara un disparador explícito. Confirmar configuración del job/webhook GitHub para builds por commit y mostrar su entrega. |
| 3. Construcción automática | Docker construye una imagen con Python, dependencias, Node/Newman y herramientas de navegador. | Mostrar `Construccion` verde y el SHA del checkout. |
| 4. Análisis estático | SonarScanner integrado con Jenkins, informes y Quality Gate bloqueante. | Mostrar en Jenkins la ejecución del SHA final y en SonarQube el análisis correspondiente a la misma revisión. |
| 5. Pruebas unitarias | Pruebas pytest/Django e integración de resultados JUnit en Jenkins. | Mostrar etapa y reporte JUnit de la ejecución final. Si se solicita demostrar mocking, abrir un test concreto que sustituya colaboradores. |
| 6. Pruebas funcionales | Selenium automatizado en el pipeline. | Mostrar la etapa y su reporte JUnit; indicar navegador y flujos cubiertos. |
| 7. Pruebas de API | OpenAPI versionado, pruebas y colecciones Newman/Postman automatizadas en el pipeline. | Mostrar un request con aserciones y la etapa Jenkins verde; enseñar Swagger UI. |
| 8. Rendimiento | JMeter y verificador automático de respuestas/límites; informes archivados. | Mostrar log, JTL e informe HTML del mismo build; explicar que la carga es una prueba base acotada, no un benchmark de capacidad máxima. |
| 9. Seguridad | OWASP ZAP Baseline se ejecuta en Jenkins contra el servicio temporal. | Mostrar reporte JSON/HTML y aclarar que el baseline es pasivo y no reemplaza pentesting. |
| 10. Issues y seguimiento | Existen issues de rediseño/API/BDD y referencias a ramas/PR en la historia del proyecto. | Mostrar GitHub Project actualizado con flujo, responsables, etiquetas, duración cuando corresponda, issues vinculados a PR/commits y notificaciones si se reclaman. La asignación de trabajo por integrante debe contrastarse con el tablero vigente. |
| 11. Entrega automática | Stage Docker tras el Quality Gate, con health check HTTP y persistencia. | Ejecutar el nuevo build en Jenkins, mostrar `Despliegue local (Docker)` verde y abrir `http://localhost:8001/`. El build #10 anterior no acredita esta etapa. |

### Gestión colaborativa: referencia para contrastar con el tablero

El resumen de responsabilidades de Práctica 08 registra esta asignación de issues. Se presenta como referencia documental, no como prueba de que todos los estados del tablero sigan vigentes:

| Integrante (usuario) | Issues/áreas de referencia |
| --- | --- |
| `chriistmas` | #26, #27; #13 indicado como completado en práctica previa. |
| `luissfernando` | #29, #28; #15 indicado como completado en práctica previa. |
| `Fllosam` | #30, #36 (con JPostigo48); #14 indicado como completado en práctica previa. |
| `JPostigo48` | #31, #34, #36; #17 indicado como completado en práctica previa. |
| `rcenaov` | #25; #16 indicado como completado en práctica previa. |
| `Cristhianepcc` | #32, #33, #35, #18. |

Antes de exponer, abrir los issues y el Project actuales: contrastar responsables, estado, checklist de aceptación, PR/commits que los cierran y notificaciones. No atribuir un módulo o commit a una persona basándose solo en esta tabla.

## 7. Demostración recomendada

### Preparación

1. Verificar que la rama/commit que se expondrá esté publicado y que Jenkins esté configurado para esa revisión.
2. Levantar los contenedores de Jenkins y SonarQube desde su Compose; confirmar que Jenkins ve Docker, la red configurada y SonarQube.
3. Confirmar que el job puede leer el SonarQube server `SonarQubeLocal`, el webhook de Quality Gate y los tres IDs de credenciales de despliegue.
4. Ejecutar **Build Now**. No copiar ni proyectar valores de credenciales.

### Secuencia de exposición

1. **Presentar el producto:** abrir la portada de Conecta UNSA, describir actores y enseñar una recomendación o convocatoria.
2. **Explicar el diseño:** mostrar el diagrama de arquitectura y los contextos; aclarar monolito modular vs. microservicios.
3. **Mostrar el contrato:** abrir Swagger UI y ejecutar, si el entorno lo permite, una operación de consulta no destructiva.
4. **Recorrer Jenkins:** mostrar etapas, SHA, estado final, informes JUnit, JMeter y ZAP. Explicar que despliegue depende del Quality Gate.
5. **Verificar SonarQube:** abrir el proyecto, fecha/revisión del análisis, Quality Gate y cobertura para el mismo SHA.
6. **Mostrar el CD:** abrir `http://localhost:8001/`, comprobar la aplicación y explicar qué contenedores/volúmenes sobreviven al build.
7. **Cerrar con gestión de cambios:** mostrar una tarea del Project y seguir su issue, PR, commit y estado integrado.

### Esquema de 5 diapositivas

1. **Problema y producto:** propósito, actores y funciones clave.
2. **Arquitectura:** frontend REST, Django modular, PostgreSQL y límites de contexto.
3. **Evolución y colaboración:** repositorio, ramas, issues/Project, PR y roles del equipo.
4. **Calidad automatizada:** pruebas, API/Newman, Selenium, JMeter, ZAP, SonarQube y Gate.
5. **Entrega y resultado:** Docker, localhost:8001, datos persistentes, evidencia del build y límites de demostración local.

### Guion breve

> “Conecta UNSA reúne convocatorias laborales para estudiantes, egresados y empresas, con moderación de la Bolsa de Trabajo. Evolucionamos el sistema a un monolito modular Django: los contextos conservan sus responsabilidades, la API REST define la frontera con el frontend y PostgreSQL mantiene la persistencia. Para reducir regresiones, Jenkins construye la aplicación, ejecuta pruebas unitarias, API y funcionales, mide rendimiento, hace un análisis pasivo de seguridad y envía cobertura y resultados a SonarQube. El Quality Gate decide si puede continuar. Si se aprueba, Jenkins actualiza una imagen Docker local, conserva los datos y verifica una respuesta HTTP. Este despliegue se limita a localhost para la demostración; no lo presentamos como producción.”

No presentar los resultados registrados como si provinieran de la ejecución actual. Sustituirlos por el número y los informes del build que se muestre.

## 8. Preguntas probables del docente

**¿Por qué es un monolito modular y no microservicios?**
Los módulos tienen responsabilidades y contratos diferenciados, pero comparten proceso, base de datos y despliegue. Esto conserva transacciones locales y reduce complejidad operativa; la separación lógica no implica servicios independientes.

**¿Qué diferencia hay entre CI y CD en este trabajo?**
La integración continua verifica de forma repetible los cambios: construye, prueba y analiza. La entrega/despliegue ocurre en la etapa final, que se ejecuta solo después del Quality Gate y reemplaza la instancia Docker local si las etapas previas pasan.

**¿Qué detiene el despliegue cuando hay problemas?**
Una etapa fallida detiene las siguientes. El Quality Gate espera el resultado de SonarQube y `abortPipeline: true` evita avanzar si el Gate no es aprobado.

**¿SonarQube reemplaza las pruebas?**
No. El análisis estático busca patrones de calidad y defectos; pruebas unitarias, de API y funcionales verifican comportamientos ejecutables. Son complementarios.

**¿Qué cubren JMeter y ZAP?**
JMeter ejecuta una carga acotada con criterios de respuesta/tiempo para detectar regresiones básicas. ZAP Baseline realiza análisis pasivo del servicio de pruebas. Ninguno demuestra capacidad máxima ni reemplaza una auditoría de seguridad.

**¿El despliegue es público o de producción?**
No. El puerto está enlazado a loopback y usa cuentas de demo. Sirve para demostrar CD en el equipo local; no tiene dominio público ni el conjunto de controles de producción.

**¿Qué pasa con datos al detener contenedores?**
Los contenedores pueden detenerse o recrearse conservando los volúmenes Docker. Eliminar volúmenes sí borra datos persistentes; no usar `down -v` o comandos de prune como parte de una parada rutinaria.

**¿Por qué no se configuró el login de Google para la demo?**
El pipeline puede desplegar datos sintéticos sin depender de un proveedor externo ni de secretos OAuth. Las credenciales de Jenkins se inyectan como secretos; no se muestran en el código ni en la presentación.

## 9. Lista final de evidencias

- [ ] Repositorio y README estructurado; ramas, PR y commits visibles.
- [ ] GitHub Project/Kanban actualizado, con issues, etiquetas, responsables, estados y trazabilidad.
- [ ] Jenkins Stage View del build actual, con SHA y todas las etapas verdes.
- [ ] Resultados JUnit de pruebas unitarias/API y Selenium.
- [ ] Resultado Newman/Postman y contrato Swagger/OpenAPI.
- [ ] Informes JMeter y OWASP ZAP archivados por el build.
- [ ] SonarQube Quality Gate y cobertura para el mismo SHA del build.
- [ ] Etapa `Despliegue local (Docker)` verde y aplicación accesible en `localhost:8001`.
- [ ] Capturas Postman pedidas en la guía de evidencias, sin tokens, cabeceras ni variables sensibles.
- [ ] Participación individual respaldada con tareas, checklist, commits de código y PR vinculados.

La guía de ejecución y las capturas requeridas están en [validacion-ci.md](./validacion-ci.md); la documentación de producto y comandos está en el [README](../../../README.md).

## Referencias del proyecto

- [README y arquitectura](../../../README.md)
- [Jenkinsfile](../../../Jenkinsfile)
- [Diagrama del pipeline](../../diagrams/jenkins.svg)
- [Contrato OpenAPI](../../openapi.yaml)
- [Colecciones Postman y capturas](../../postman/README.md)
- [Plan de rendimiento JMeter](../../../tests/performance/api-baseline.jmx)
- [Verificador de resultados JMeter](../../../scripts/verify_jmeter.py)
- [Validación CI y evidencias requeridas](./validacion-ci.md)
- [Responsabilidades de Práctica 08](../../practicas/pr8_resumen_por_integrante.txt)
