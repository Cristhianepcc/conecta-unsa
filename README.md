# Conecta UNSA

Conecta UNSA centraliza las oportunidades laborales de la Universidad Nacional de San Agustín. Estudiantes y egresados consultan recomendaciones, guardan convocatorias y comparten credenciales con su consentimiento. Los reclutadores registran su empresa y publican oportunidades. La Bolsa de Trabajo modera las publicaciones y difunde avisos. La selección se realiza en el destino de postulación que indica cada empresa.

## Índice

- [Inicio rápido](#inicio-rápido)
- [Arquitectura](#arquitectura) · [DDD en el código](#ddd-en-el-código) · [Principios de ingeniería](#principios-de-ingeniería) · [Patrones de diseño](#patrones-de-diseño)
- [API REST](#api-rest) · [OpenAPI y Swagger UI](#openapi-y-swagger-ui) · [Frontend desacoplado](#frontend-desacoplado)
- [Persistencia](#persistencia) · [Seguridad](#seguridad) · [Pruebas y calidad](#pruebas-y-calidad)
- [Automatización](#automatización) · [Integración continua y despliegue](#integración-continua-y-despliegue)
- [Repositorio](#repositorio) · [Evolución técnica](#evolución-técnica) · [Documentación complementaria](#documentación-complementaria)

## Inicio rápido

**Linux** requiere Git, Bash, GNU Make y Docker Engine con Docker Compose. **Windows** requiere Git for Windows, PowerShell y Docker Desktop en modo de contenedores Linux. Usa una versión de Compose que admita `up --wait` y `--wait-timeout`.

```bash
git clone --branch refactor/frontend-paridad-visual https://github.com/Cristhianepcc/conecta-unsa.git
cd conecta-unsa
make dev
```

```powershell
git clone --branch refactor/frontend-paridad-visual https://github.com/Cristhianepcc/conecta-unsa.git
Set-Location conecta-unsa
.\dev.ps1
```

El arranque crea `.env.compose` al primer uso, construye la imagen de Django si falta para los insumos vigentes y espera la comprobación de salud de PostgreSQL. Después aplica migraciones, completa el catálogo y la configuración base sin sustituir valores existentes, inicia Django con recarga automática y comprueba sus rutas. Python, PostgreSQL, Chromium y Newman pertenecen al entorno de contenedores.

| Interfaz | Acceso local predeterminado |
| --- | --- |
| Frontend principal | <http://127.0.0.1:8000/> |
| Django Admin | <http://127.0.0.1:8000/admin/> |
| Contrato OpenAPI | <http://127.0.0.1:8000/api/v1/openapi/> |
| Swagger UI | <http://127.0.0.1:8000/api/v1/swagger/> |

`make seed` o `.\dev.ps1 seed` carga la demostración local. El arranque genera `DEMO_PASSWORD` en `.env.compose`. Tras sembrar los datos, usa esa contraseña para ingresar al acceso de demostración de egresado o moderación. La empresa de ejemplo entra por el acceso empresarial. El acceso de demostración requiere `DEBUG`, `DEMO_MODE` y `FRONTEND_DEMO_LOGIN`. Para habilitar el flujo real de Google, configura `GOOGLE_CLIENT_ID` y `GOOGLE_CLIENT_SECRET` en ese archivo y registra en el proveedor el callback de Django `/accounts/google/login/callback/` con el origen que uses. Reinicia el entorno para aplicar cambios. El correo local se registra en consola.

Si el puerto está ocupado, cambia `DEV_PORT` en `.env.compose`. Si un servicio falla al iniciar, revisa `make logs` o `.\dev.ps1 logs db web` y comprueba que Docker esté iniciado.

## Arquitectura

![Arquitectura de Conecta UNSA con un frontend REST, un backend Django y PostgreSQL](docs/diagrams/arquitectura.svg)

El **monolito modular** usa Python 3.13, Django 6.0 y PostgreSQL 16. Las apps de negocio se instalan en un único proyecto Django, se despliegan juntas y comparten una base. Los contextos se comunican mediante funciones Python, IDs y proyecciones publicadas. La API, implementada con Django REST Framework, establece una frontera HTTP con el navegador. Servir el frontend en otro origen cambia la distribución de la presentación. Los contextos conservan el mismo proceso de backend, el mismo ciclo de despliegue y transacciones locales.

| Entrada | Responsabilidad |
| --- | --- |
| Frontend desacoplado | `frontend/` reúne recursos estáticos y consume `/api/v1/` para todas las operaciones de negocio. Django entrega el mismo shell en `/` que puede servirse en un origen separado. |
| Infraestructura Django | `/accounts/` aloja Google/allauth y recuperación de contraseña. `/frontend/` mantiene el puente institucional y `/admin/` la administración técnica. |
| API y composición | `conecta_unsa/api/` valida y traduce HTTP. `conecta_unsa/composicion/` combina contextos para portada, detalle, paneles y moderación sin desplazar sus reglas de negocio. |

El despliegue conjunto facilita reutilizar el modelo, aplicar cambios coordinados y mantener escrituras atómicas entre contextos. A cambio, los módulos comparten recursos, esquema y ciclo de publicación. Escalar Django escala el backend en conjunto. La frontera HTTP permite evolucionar la presentación de forma independiente y conserva la operación de un único backend.

Las integraciones actuales son Google Workspace mediante django-allauth, correo mediante el backend de Django configurable con SMTP de Resend y un adaptador de padrón con datos de demostración. El resumen de oportunidades se ejecuta por comando de gestión. Un padrón institucional real requiere sustituir el proveedor de demostración por un servicio autorizado.

## DDD en el código

La publicación y selección de oportunidades forman el núcleo del producto. Convocatorias posee sus estados, alertas y requisitos. Matching aplica reglas propias sobre las proyecciones de oportunidades y talento. Identidad, empresas, catálogo, configuración y avisos aportan capacidades de soporte. Las apps Django organizan código y migraciones. La frontera DDD se reconoce por quién posee los datos y las decisiones.

![Mapa de los contextos de negocio y sus dependencias principales](docs/diagrams/contextos.svg)

| Contexto y app | Responsabilidad y relación |
| --- | --- |
| Configuración operativa · `core` | Publica parámetros legales, pesos, elegibilidad y allowlist administrativa. Usuarios, Convocatorias y Matching interpretan esos valores en sus propias reglas. La API compone portada y moderación por encima de los contextos. |
| Taxonomía académica · `taxonomia` | Posee áreas, facultades, carreras y grupos afines. Publica IDs y selecciones activas para Usuarios, Convocatorias e Integraciones. |
| Identidad y Talento · `usuarios` | Posee roles, consentimiento, perfiles, preferencias y credenciales. Consulta configuración, catálogo y padrón. Publica la identidad del actor y las proyecciones de talento que consume Matching. |
| Empresas · `empresas` | Posee RUC, activación, perfil y vínculo del reclutador. Aprovisiona su cuenta mediante Usuarios y expone a Convocatorias los datos de la empresa. |
| Convocatorias · `convocatorias` | Posee publicación, edición, moderación, transparencia, vigencia, interacciones y destino de postulación. Consume empresa, catálogo y configuración. Publica candidatas a Matching. |
| Matching · `matching` | Calcula elegibilidad, afinidad, compatibilidad y alcance con proyecciones de Convocatorias, Usuarios y Core. Sus resultados se calculan a partir de los datos de esos contextos. |
| Notificaciones · `notificaciones` | Posee buzón, lectura, comunicados e historial de resúmenes. Consulta destinatarios en Usuarios y oportunidades en Matching. La composición de moderación le solicita crear el aviso. |
| Adaptador de padrón · `integraciones` | Traduce una coincidencia de DNI a `ResultadoPadron` y resuelve la carrera en Taxonomía. Es una capa anticorrupción al servicio de Identidad y Talento. |

![Capas y dependencias implementadas en el módulo Convocatorias](docs/diagrams/capas-convocatorias.svg)

- **Presentación y aplicación.** Los adaptadores interpretan solicitudes y llaman a casos de uso como `publicar_rest`, `decidir_revision` y `feed`. La aplicación coordina transacciones y consume contratos públicos de otros contextos.
- **Entidades y agregados.** `Convocatoria`, `Empresa` y `PerfilTalento` tienen identidad persistente. `Convocatoria` coordina la actualización de sus `CarreraObjetivo` desde el editor. `PerfilTalento` y sus `CarreraExtra` se actualizan en el caso de uso de preferencias. Son límites de escritura observables, con modelos que también cumplen funciones ORM.
- **Valores y contratos.** `Peso` y `ParametrosConvocatoria` son valores inmutables sin identidad independiente en el cálculo. `EmpresaFicha`, `PerfilMatching` y `Aviso` son DTOs de lectura. Los consumidores reciben el conjunto de datos que el proveedor decide publicar.
- **Dominio e infraestructura.** `dominio/reglas.py`, `dominio/moderacion.py` y `matching/dominio/politicas.py` trabajan con valores y políticas sin importar Django. En aplicación todavía hay acceso directo al ORM propio. La consulta de similitud con `pg_trgm` reside en infraestructura. Los puntos de entrada de aplicación actúan como puertos entre contextos.

**Ejemplo de moderación.** Al observar una convocatoria, Django despacha el POST a `Revisar.post` en `api/core.py`. `AccionModeracion` exige comentario y el adaptador comprueba el rol. `composicion.moderacion.revisar` abre una transacción y llama a `decidir_revision`, que bloquea la fila y delega a `flujo.observar`. `validar_transicion` comprueba la transición. Cuando existe reclutador vinculado, `crear_aviso_observacion` escribe el aviso en la misma transacción. El fallo de esa escritura revierte la observación. El adaptador devuelve estado y comentario.

## Principios de ingeniería

| Principio SOLID | Evidencia y alcance |
| --- | --- |
| **S · Responsabilidad única** | `conecta_unsa/api/convocatorias.py` adapta HTTP, `aplicacion/editor.py` coordina el caso de uso y `dominio/transparencia.py` calcula el puntaje. Algunos modelos aún reúnen persistencia y comportamiento propio. |
| **O · Abierto a extensión** | `CHECKS_TRANSPARENCIA` concentra los criterios y Core publica sus pesos desde PostgreSQL. Cambiar pesos es configuración. Un criterio nuevo también requiere su regla y pruebas. |
| **L · Sustitución de Liskov** | `AdaptadorSocial` conserva el contrato de alta de allauth y agrega la creación de `Perfil`. `AutenticacionJWT` conserva la verificación de Simple JWT y agrega la restricción de las identidades sintéticas a su entorno. |
| **I · Segregación de interfaces** | `perfil_matching` entrega preferencias y logros pertinentes para el ranking. `actor_rest` resuelve identidad, rol y destino. Los consumidores dependen de contratos distintos según su tarea. |
| **D · Inversión de dependencias** | `compatibilidad(perfil, conv)` recibe datos ya resueltos. La aplicación prepara esas entradas y el dominio queda aislado de Django. La aplicación sigue importando modelos y adaptadores concretos en varios flujos. |

La cohesión se comprueba con pruebas que examinan imports, ciclos entre contextos y entradas permitidas. La encapsulación de transiciones en `flujo.py` y `dominio/moderacion.py` concentra invariantes. La composición combina Convocatorias y Matching para enriquecer el detalle y mantiene la dependencia de Matching hacia Convocatorias. El criterio de **Clean Code** se observa en nombres como `marcar_leidas` y `decidir_revision`, y en errores específicos como `TransicionInvalida` que permiten preservar el significado del fallo al traducirlo a HTTP.

DRY se aplica al reutilizar el cálculo de transparencia para envío, edición y borrador. KISS y YAGNI se concretan en funciones de aplicación, consultas ORM acotadas y un comando de resumen en el proceso de Django. La configuración de elegibilidad, pesos y requisitos legales vive en Core. La configuración de entorno y secretos llega mediante variables. Cambiar la presentación o los parámetros tiene puntos de modificación definidos y comprobables. [Pruebas de fronteras](conecta_unsa/test_arquitectura.py) · [Configuración operativa](apps/core/aplicacion/configuracion.py)

## Patrones de diseño

| Patrón | Uso y beneficio |
| --- | --- |
| **Service Layer** | `publicar_rest` y `decidir_revision` coordinan operaciones de aplicación, propiedad y transacciones. El adaptador HTTP permanece centrado en el contrato. |
| **Adapter y capa anticorrupción** | DRF adapta HTTP, allauth adapta el login de Google, `infraestructura/correo.py` adapta el correo y `padron.consultar_dni` traduce el registro académico al vocabulario local. La lógica de negocio recibe entradas acotadas. |
| **DTO** | `EmpresaFicha`, `FichaConvocatoria` y `Recomendacion` publican formas de lectura. Los contextos consumidores reutilizan esos datos sin navegar las relaciones ORM del proveedor. |
| **Estrategias mediante funciones** | `CHECKS_TRANSPARENCIA` despacha verificadores por criterio. `REGLAS_POR_TIPO` selecciona requisitos de publicación por tipo. Las variaciones se definen en un lugar y comparten el mecanismo de evaluación. |
| **Inyección explícita de colaboradores** | El dominio de transparencia recibe pesos tipados. Matching aplica políticas sobre proyecciones recibidas de aplicación. Las pruebas sustituyen estas entradas directamente mediante argumentos. |
| **Consulta encapsulada sobre ORM** | `candidatas_vigentes`, `fichas_empresa` y `buscar_duplicados` concentran consultas del propietario. Django ORM aporta la abstracción de persistencia. Los contextos exponen consultas específicas siguiendo la [decisión de Empresas](apps/empresas/ARCHITECTURE.md). |

## API REST

La API v1 identifica recursos bajo `/api/v1/`. `GET` consulta, `POST` crea o ejecuta una acción, `PUT` establece el estado completo del recurso que indica el contrato, `PATCH` aplica cambios parciales y `DELETE` elimina la credencial propia autorizada. El detalle de convocatorias registra una vista y los listados de guardadas e historial calculan afinidad sin crear nuevas interacciones.

Las entradas se validan con serializadores DRF. `Entrada` rechaza campos desconocidos y los serializadores definen tipos, límites y enumeraciones. Los casos de uso verifican relaciones, propiedad y reglas de negocio. Registro y edición de empresas aceptan `multipart/form-data` para imágenes. Las demás escrituras usan JSON según el contrato. Los montos decimales se representan como cadenas en PEN.

El éxito devuelve `{"data": ...}` con `200` o `201`. `204` carece de cuerpo. Los errores controlados devuelven `{"error":{"codigo":"validacion","mensaje":"…","campos":{}}}`, con `campos` en los errores `400`. `401` indica autenticación ausente o inválida, `403` permiso insuficiente, `404` recurso ausente o fuera del ámbito, `405` método incompatible y `409` conflicto de estado.

El acceso de demostración recibe `rol` y `password`. Fuera del entorno habilitado responde `404`. El acceso empresarial recibe `username` y `password` y entrega `access`, `refresh` y `cuenta` en `data`. Renovación y cierre reciben `{"refresh":"<refresh>"}`. El guardado de convocatorias establece `{"guardada":true}` o `{"guardada":false}` mediante `PUT` y puede repetirse con el mismo estado de destino.

![Flujo REST de una observación administrativa y persistencia transaccional del aviso](docs/diagrams/flujo-rest.svg)

Por ejemplo, `POST /api/v1/admin/convocatorias/42/revision/` recibe `{"accion":"observar","comentario":"Completar el alcance del puesto"}` con un access token de administración. La salida `200` incluye `id`, `estado`, `comentario_revision` y `fecha_publicacion`.

### Inventario de operaciones

Las rutas de la tabla son relativas al prefijo **`/api/v1/`**. El acceso protegido usa JWT salvo el canje institucional por sesión Django y CSRF. Renovación y cierre reciben el refresh. Portada, registro empresarial y credencial pública activa son de acceso público.

#### Autenticación e identidad

| ID | Método | Ruta | Propósito |
| --- | --- | --- | --- |
| AUTH-01 | POST | `auth/empresa/` | Autenticar una empresa |
| AUTH-02 | POST | `auth/institucional/` | Canjear una sesión Google Workspace verificada |
| AUTH-03 | POST | `auth/refresh/` | Rotar el refresh token |
| AUTH-04 | POST | `auth/logout/` | Revocar el refresh token |
| AUTH-05 | POST | `auth/demo/` | Autenticar una cuenta sintética en desarrollo |
| USR-01 | GET | `usuarios/me/` | Leer la identidad autenticada |
| USR-02 | GET | `usuarios/me/perfil/` | Leer el perfil de talento |
| USR-03 | PUT | `usuarios/me/perfil/` | Completar el perfil y otorgar consentimiento |
| USR-04 | PATCH | `usuarios/me/preferencias/` | Editar preferencias propias |
| USR-05 | POST | `usuarios/me/credenciales/` | Agregar una credencial autodeclarada |
| USR-06 | DELETE | `usuarios/me/credenciales/{id}/` | Eliminar una credencial autodeclarada propia |
| USR-07 | PUT | `usuarios/me/credencial-publica/` | Activar o revocar la credencial pública |
| USR-08 | GET | `usuarios/credenciales-publicas/{slug}/` | Leer una credencial pública activa |

#### Empresas y convocatorias

| ID | Método | Ruta | Propósito |
| --- | --- | --- | --- |
| EMP-01 | POST | `empresas/` | Registrar empresa y cuenta de reclutador |
| EMP-02 | GET | `empresas/me/` | Leer la empresa vinculada |
| EMP-03 | PATCH | `empresas/me/` | Editar la empresa vinculada y sus imágenes |
| EMP-04 | GET | `empresas/me/dashboard/` | Consultar métricas de la empresa |
| CON-01 | GET | `convocatorias/{id}/` | Leer una convocatoria visible |
| CON-02 | POST | `convocatorias/` | Enviar una convocatoria válida |
| CON-03 | PATCH | `convocatorias/{id}/` | Corregir y reenviar una convocatoria propia |
| CON-04 | POST | `convocatorias/{id}/postulacion/` | Obtener el medio de postulación externo |
| CON-05 | PUT | `convocatorias/{id}/guardado/` | Fijar el estado de guardado |
| CON-06 | GET | `convocatorias/guardadas/` | Listar convocatorias guardadas |
| CON-07 | GET | `convocatorias/historial/` | Listar convocatorias visitadas |
| CON-08 | GET | `convocatorias/{id}/edicion/` | Leer la convocatoria propia para edición |
| CON-09 | POST | `convocatorias/transparencia/` | Evaluar transparencia sin guardar el borrador |

#### Consultas, avisos y moderación

| ID | Método | Ruta | Propósito |
| --- | --- | --- | --- |
| MAT-01 | GET | `matching/feed/` | Consultar recomendaciones de Matching |
| NOT-01 | GET | `notificaciones/` | Consultar el buzón sin cambiar su lectura |
| NOT-02 | PATCH | `notificaciones/lectura/` | Marcar avisos propios como leídos |
| TAX-01 | GET | `taxonomia/` | Consultar el catálogo académico activo |
| INT-01 | GET | `integraciones/validar-dni/` | Validar un DNI contra el padrón |
| COR-01 | GET | `inicio/` | Obtener datos de portada |
| COR-02 | GET | `admin/convocatorias/` | Listar convocatorias en revisión |
| COR-03 | GET | `admin/convocatorias/{id}/` | Abrir el detalle de moderación |
| COR-04 | POST | `admin/convocatorias/{id}/revision/` | Aplicar una decisión de moderación |
| COR-05 | POST | `admin/convocatorias/aprobacion-lote/` | Aprobar pendientes limpias en lote |

El contrato existente se amplió con proyecciones y operaciones específicas para el editor. `CON-08` expone la ficha privada al reclutador propietario y `CON-09` calcula transparencia de borrador con las reglas vigentes sin persistir cambios. Los campos de contacto y las bandas confidenciales conservan sus restricciones de visibilidad. [Contratos de entrada y salida](docs/api/contratos-v1.md)

## OpenAPI y Swagger UI

**OpenAPI 3.0.3** describe rutas, tipos, seguridad y respuestas. `EsquemaV1` y el registro de operaciones de `conecta_unsa/api/esquema.py` alimentan drf-spectacular. **Swagger UI** presenta ese esquema y permite explorar peticiones. **Postman** contiene las peticiones y aserciones de aceptación que ejecuta Newman.

`make openapi` en Linux o `.\dev.ps1 openapi` en Windows genera `docs/openapi.yaml` mediante `manage.py spectacular --validate --fail-on-warn`. `validate` genera una copia temporal y compara su contenido con la versión publicada. `OpenAPITests` comprueba además el esquema, las rutas montadas, las operaciones documentadas y la cobertura de rutas en Postman. [Esquema versionado](docs/openapi.yaml) · [Pruebas de consistencia](conecta_unsa/api/test_esquema.py)

## Frontend desacoplado

La aplicación estática utiliza HTML, CSS y módulos JavaScript, con Tailwind 3.4.17 local para estilos responsive, Alpine para interacciones, Lucide para iconos, Inter para tipografía y qrcode-generator para las credenciales. Los módulos `*-vista.js` portan la presentación original. `app.js` resuelve rutas hash, layouts y acciones. `marcado.js` escapa texto y atributos y `api.js` centraliza `fetch`, errores y autenticación. Los recursos de Alpine, Lucide, Inter y QR requieren acceso a sus CDN.

La paridad se recuperó portando los layouts, componentes y estilos a módulos de presentación y ampliando las proyecciones REST. El shell se sirve en `/` y usa rutas hash para navegar, incluidas ayuda, privacidad y términos. Los enlaces anteriores bajo `/app/` y las URLs públicas antiguas redirigen al shell o a sus pantallas actuales. Las tarjetas de guardadas e historial reciben afinidad aunque la convocatoria quede fuera del feed. El editor empresarial recupera datos privados de la ficha y consulta el cálculo de transparencia. La revisión comparó 19 pantallas en móvil y escritorio. El buzón REST conserva el marcado explícito de lectura y el enlace de credencial pública apunta al frontend que lo emite.

El cliente mantiene los tokens en memoria de la pestaña, comparte una renovación cuando coinciden varias solicitudes y limpia la sesión de cliente al cerrar. Al recargar desaparecen los tokens. El usuario institucional puede canjear una sesión Django vigente y la empresa vuelve a autenticarse. El manifest y el service worker usan el directorio del shell como alcance. El worker conserva solo el shell y su lista explícita de recursos públicos. La activación limpia cachés anteriores y el frontend retira el registro de `/app/`. Las solicitudes REST, autenticación, medios y administración pasan al servidor.

**Origen independiente.** Sirve una copia de `frontend/` con un servidor estático y cambia `API_BASE` en `config.js` a la URL del backend, por ejemplo `http://127.0.0.1:8000/api/v1/`. En el proceso Django define `FRONTEND_ORIGINS=http://127.0.0.1:5173` y `FRONTEND_URL=http://127.0.0.1:5173/` si el shell se publica en el puerto 5173. Usa el mismo host y esquema en desarrollo, y HTTPS dentro del mismo sitio en producción para el puente de sesión. El callback OAuth, Django Admin y la recuperación de contraseña pertenecen al backend. La recuperación usa enlaces de un solo uso de allauth y vuelve a la pantalla de acceso de la SPA. [Montaje y sesión del frontend](frontend/README.md)

## Persistencia

Django ORM administra el esquema y las migraciones versionadas. PostgreSQL ejecuta las restricciones y ofrece `pg_trgm` para alertas de títulos similares dentro de una empresa. Las listas y proyecciones de Matching se calculan a partir de perfiles, configuración y candidatas vigentes. El estado del aviso y su registro permanecen en Notificaciones.

| Relación | Representación |
| --- | --- |
| Cuenta Django → perfiles y reclutador | `Perfil` contiene rol y consentimiento. `PerfilTalento` y `Reclutador` se vinculan con la cuenta. Cada empresa admite un reclutador vinculado. |
| Talento → credenciales y carreras | El perfil posee `Credencial` y `CarreraExtra`. Las carreras principal y adicionales se referencian por ID. Taxonomía posee la jerarquía `Area` → `Facultad` → `Carrera`. |
| Empresa → convocatorias → carreras objetivo | `Convocatoria.empresa_id` y `CarreraObjetivo.carrera_id` son referencias escalares en Python con integridad física en PostgreSQL. |
| Cuenta y convocatoria → interacciones | `InteraccionConvocatoria` mantiene un registro único por cuenta, convocatoria y tipo de interacción. |
| Cuenta → avisos e historial de envíos | `Notificacion` pertenece a un usuario. `ResumenSemanalLog` relaciona el resumen con `ConvocatoriaEnviada` por IDs. |

Se conservan unicidad del RUC, restricciones para carreras referenciadas y relaciones de autenticación. Las migraciones de referencias por ID coordinaron el estado de Django con las FK físicas y conservaron las tablas y datos previos. El registro empresarial agrupa cuenta y vínculo en una transacción. La corrección REST de una convocatoria y la observación con su aviso también tienen límites transaccionales.

Compose mantiene los datos de desarrollo en `pgdata` y la carga de imágenes en `media/` del repositorio montado. Las pruebas usan otro servicio PostgreSQL de almacenamiento efímero y una base temporal por contenedor ejecutor.

## Seguridad

- **Identidad.** La empresa autentica su cuenta vinculada con Django. Google Workspace se integra mediante allauth. `AUTH-02` exige la marca de procedencia de Google, el dominio institucional, correo verificado, una cuenta activa y CSRF en la sesión Django. La selección de un panel en el navegador carece de autoridad sobre el rol.
- **JWT.** Las operaciones privadas reciben `Authorization: Bearer <access>`. Simple JWT firma con HS256. El access dura 5 minutos y el refresh dura 7 días. La renovación rota el refresh y revoca el anterior. El cierre revoca el refresh y el cliente elimina la sesión Django del puente. Un access emitido mantiene su plazo de expiración respecto del cierre. El servidor comprueba también el estado de la cuenta.
- **Autorización.** `ActorPermitido` resuelve el actor desde la cuenta. El rol administrativo depende de la allowlist. Las operaciones comprueban además propiedad, vínculo, estado y visibilidad en el caso de uso. Por ejemplo, conocer el ID de una convocatoria ajena no da acceso al editor privado.
- **Orígenes y entradas.** CORS permite los orígenes configurados para v1 y el endpoint de seguridad del puente. La sesión y el canje institucional aplican CSRF. Los serializadores y casos de uso validan entradas, incluidas referencias y transiciones. El frontend escapa el marcado y la API establece cabeceras contra caché.
- **Privacidad.** El perfil distingue consentimiento de datos, matching y publicación de la credencial. La credencial pública exige opt-in, cuenta activa y slug vigente. Devuelve solo los logros autorizados, omite DNI y correo privado y usa `X-Robots-Tag: noindex, nofollow`. El sello institucional y su fecha se publican según la evidencia registrada.
- **Entornos.** `.env.compose` y `.env` están ignorados por Git. Usa variables de entorno para `SECRET_KEY`, `JWT_SIGNING_KEY`, `DATABASE_URL` y los secretos de proveedores. Producción requiere `DEBUG=False`, `DEMO_MODE=False`, `FRONTEND_DEMO_LOGIN=False`, HTTPS y orígenes explícitos. Desarrollo confina la publicación a loopback y dirige el correo a consola. Las pruebas usan un backend de correo en memoria.

## Pruebas y calidad

| Nivel | Qué comprueba |
| --- | --- |
| Unitarias | Reglas de publicación, cálculos, elegibilidad, formas de entrada y colaboradores de servicios. Ejemplos en `apps/empresas/` y `apps/matching/`. |
| Integración | Persistencia, restricciones, flujos transaccionales y roles con Django y PostgreSQL. |
| Arquitectura | Imports, ciclos, uso de fronteras públicas y aislamiento de los paquetes de dominio. |
| API REST | Serialización, errores, permisos, JWT, vistas montadas y consistencia de OpenAPI. |
| BDD y Newman | Gherkin expresa precondiciones, acciones y resultados. El validador alinea escenarios con Postman. Newman ejecuta las colecciones y sus aserciones contra Django con datos de prueba preparados. |
| Selenium y regresión | Recorre los roles en la SPA, verifica el origen independiente y comprueba paridad de presentación, acciones y persistencia. |
| Cobertura y análisis estático | Coverage mide ejecución de líneas y ramas y genera XML y HTML. SonarScanner entrega a SonarQube el análisis estático, JUnit y cobertura XML para su evaluación. |

**Validación del frontend único.** En PostgreSQL 16.16 local pasaron **203 pruebas y 81 subpruebas** en 271,48 s. Se incluyeron Selenium desde la raíz y desde otro origen, 38 comparaciones visuales y la comprobación del worker de la PWA. Newman aprobó **76 solicitudes y 152 aserciones**. La comprobación BDD cubrió 12 features y ocho colecciones. Queda pendiente ejecutar esta revisión con Docker, el pipeline remoto Jenkins y el login de Google con una cuenta institucional real. [Resultados y comparación visual](docs/evidencias/practica-08/bloque-13/validaciones.md)

**Referencia anterior al retiro de las vistas Django.** Ejecutó `.\dev.ps1 validate` con Docker real en Windows. Django reportó una configuración válida y ninguna migración por generar. OpenAPI se validó. Se aprobaron **238 pruebas y 43 subpruebas en 185,20 s**, con **13 features Gherkin, 8 colecciones Postman y 78 escenarios concordantes**. Hubo 113 advertencias no bloqueantes asociadas a `staticfiles/` ausente y una interfaz obsoleta de Selenium. Una ejecución separada de Newman desde el lockfile registró 78 solicitudes y 156 aserciones aprobadas. [Registro de ejecución y alcance](docs/evidencias/practica-08/bloque-11/resultados.json)

## Automatización

`Makefile` y `dev.ps1` ejecutan `scripts/dev.sh`. La orquestación de Compose y las comprobaciones de arranque se mantienen en un lugar. `scripts/tasks.sh` centraliza las tareas de Django, pruebas y generación de informes para los contenedores locales y Jenkins. La imagen se identifica por los insumos de construcción. El código se monta para permitir recarga sin reconstruirla al editar. Dockerfile, dependencias Python versionadas y el lockfile de Newman fijan el entorno compartido.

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

## Integración continua y despliegue

![Etapas configuradas del pipeline Jenkins y publicación de informes](docs/diagrams/jenkins.svg)

Jenkins ejecuta checkout y construye la imagen de la revisión. Levanta PostgreSQL 16 por ejecución y espera con `pg_isready`. Las pruebas de aplicaciones incluyen API y Newman; la etapa funcional ejecuta Selenium. La cobertura genera `coverage.xml`. Para análisis dinámico, el pipeline inicia una instancia temporal de Django con `DEBUG=False`; desactiva el redireccionamiento HTTPS solo dentro de la red CI aislada, que no tiene proxy TLS. JMeter envía 50 solicitudes al inicio de la API con hasta cinco usuarios concurrentes y falla ante respuestas distintas de HTTP 200 o superiores a cinco segundos; publica también el informe HTML. OWASP ZAP ejecuta un análisis pasivo baseline. SonarScanner consume el XML y los informes JUnit. El pipeline espera el Quality Gate hasta diez minutos y aborta ante fallo.

Después de un Quality Gate aprobado, `Despliegue local (Docker)` actualiza la aplicación en `http://localhost:8001/`. La instancia queda ejecutándose en el host Docker; PostgreSQL, los medios y los estáticos usan volúmenes persistentes y no se eliminan en `post`. El servicio solo publica el puerto en loopback y usa cuentas de demo; no es un despliegue de producción ni requiere Google OAuth. Antes del primer build con esta etapa, crea en Jenkins tres credenciales de tipo **Secret text** con los IDs `conecta-local-secret-key`, `conecta-local-db-password` y `conecta-local-demo-password`. Usa una contraseña hexadecimal para `conecta-local-db-password`, pues se incorpora a `DATABASE_URL`. Mantén estables la clave y la contraseña de base de datos mientras conserves sus datos. Los valores no deben guardarse en el repositorio. El bloque `post` sigue retirando los contenedores e imagen temporales de pruebas.

La configuración usa el montaje y la red de la instalación Jenkins del equipo. La suite local y el Quality Gate de código se verificaron; la nueva etapa de despliegue queda validada al ejecutarse en Jenkins después de crear las tres credenciales. [Jenkinsfile](Jenkinsfile) · [Configuración SonarQube](sonar-project.properties)

El historial usa ramas temáticas `feature/*`, `refactor/*`, `docs/*` y `test/*` con commits convencionales. `development` integra cambios mediante PR y commits de merge. `main` es una referencia separada. La rama `refactor/frontend-paridad-visual` se revisa en el PR #64.

El despliegue versionado usa Railway con Railpack. La construcción ejecuta `collectstatic`, el paso previo al despliegue aplica `migrate --noinput` y Gunicorn sirve la aplicación WSGI. WhiteNoise sirve los estáticos. Configura un volumen persistente mediante `MEDIA_ROOT` para archivos subidos y proporciona los secretos desde el entorno de despliegue. [Configuración de Railway](railway.json)

## Repositorio

```text
apps/
  convocatorias/  empresas/  matching/       # publicación, empresas y recomendaciones
  usuarios/  taxonomia/  core/                # identidad, catálogo y configuración
  notificaciones/  integraciones/             # avisos, correo y adaptador de padrón
conecta_unsa/
  api/                                       # adaptadores REST, esquema y pruebas de API
  composicion/                               # flujos que combinan contextos
  settings.py  urls.py  frontend.py          # arranque, rutas y montaje estático
frontend/                                    # shell, módulos de presentación y cliente REST
templates/account/  static/                  # plantillas de autenticación y activos del backend
functional_tests/                            # recorridos Selenium
docs/                                        # arquitectura, API, diagramas y evidencias
specs/                                       # requisitos, diseño y escenarios de referencia
scripts/  Makefile  dev.ps1                   # tareas y entradas de automatización
Dockerfile  docker-compose.yml               # imagen y servicios locales
Jenkinsfile  sonar-project.properties        # pipeline y análisis
railway.json                                 # despliegue
```

## Evolución técnica

1. **Aplicación Django original.** Plantillas, formularios y ORM compartían vistas para catálogo, ofertas y moderación. Las relaciones entre apps permitían navegar modelos ajenos y concentraban varias responsabilidades en las vistas.
2. **Fronteras de negocio.** La refactorización separó configuración, permisos, selección y flujos de Convocatorias. Matching, Notificaciones y los paneles empezaron a consumir proyecciones y contratos públicos. Las migraciones preservaron datos y restricciones.
3. **Contrato HTTP.** Se introdujeron REST v1, JWT y una especificación OpenAPI versionada. Los escenarios Gherkin y Newman trazan el contrato desde su definición hasta la ejecución.
4. **Presentación portable.** La aplicación estática pasó a consumir REST. La recuperación de paridad restauró los layouts, amplió las proyecciones y verificó las dos interfaces y la vista móvil.
5. **Entorno reproducible.** Compose consolidó el arranque, aisló PostgreSQL de pruebas y compartió las tareas con Jenkins.
6. **Interfaz de negocio única.** El shell se trasladó a `/`. Los adaptadores HTML de negocio dieron paso a REST, con la recuperación de contraseña y Django Admin como infraestructura.

## Documentación complementaria

| Tema | Referencias |
| --- | --- |
| Arquitectura y decisiones | [Decisiones arquitectónicas](arquitectura.md) · [Mapa de contextos](docs/architecture/context-map.md) · [Contratos internos](docs/architecture/contratos-internos.md) · [Migración de fronteras](docs/architecture/plan-migracion.md) |
| Diseño y especificaciones | [Modelo de datos](modelo-datos.md) · [Taxonomía](taxonomia-unsa.md) · [Especificaciones](specs/) · [Glosario](specs/glosario.md) |
| Flujos de negocio | [Selección y afinidad](matching.md) · [Moderación](flujo-admin.md) · [Acceso y roles](auth-roles.md) · [Perfil y preferencias](perfil-preferencias.md) · [Notificaciones](notificaciones.md) |
| Presentación | [Sistema de diseño](SISTEMA-DISENO.md) · [Identidad visual](branding.md) · [Diseño de pantallas](paginas.md) · [Auditoría de portada](landing-audit.md) |
| API y frontend | [Inventario funcional](docs/api/inventario.md) · [Contratos REST](docs/api/contratos-v1.md) · [OpenAPI](docs/openapi.yaml) · [Frontend](frontend/README.md) |
| Pruebas y verificación | [Gherkin](docs/bdd/) · [Postman](docs/postman/README.md) · [Comparación histórica de interfaces](docs/evidencias/practica-08/bloque-10/comparacion-visual.md) · [Validación del entorno](docs/evidencias/practica-08/bloque-11/README.md) |
| Frontend único | [Retiro de vistas Django](docs/evidencias/practica-08/bloque-13/README.md) · [Inventario REST](docs/evidencias/practica-08/bloque-13/operaciones.md) |
| Operación y evolución | [Datos de demostración](SEED.md) · [Despliegue](deploy.md) · [Configuración de producción](A-PRODUCCION.md) · [Propuesta histórica de stack](stack-conecta-unsa.md) · [Auditoría documental y mejoras pendientes](docs/evidencias/practica-08/bloque-12/auditoria.md) |
