# Inventario funcional de CONECTA UNSA

**Práctica 08 · Bloque 1 · Issue #34 · Responsable asignado: JPostigo48**

Base examinada: `origin/development` (`66053b2`). El [contrato REST](contratos-v1.md) usa los identificadores de la tabla. Las rutas de Django y los casos de prueba indicados permiten rastrear las reglas que sustentan cada decisión.

| Módulo | Funcionalidad para un frontend desacoplado | Contratos / fuentes |
| --- | --- | --- |
| Autenticación | Login local de empresa, acceso institucional por Google, renovación y cierre de sesión, identidad y rol para navegar tras iniciar sesión. | AUTH-01–04, USR-01. [Rutas de proyecto](../../conecta_unsa/urls.py), [vistas de Usuarios](../../apps/usuarios/views.py), [adaptadores allauth](../../apps/usuarios/adapters.py), [resolución de rol](../../apps/usuarios/services.py), [pruebas](../../apps/usuarios/tests.py). |
| Usuarios | Alta del perfil con consentimientos y padrón o datos autodeclarados; lectura de perfil, preferencias, alta y baja de credenciales autodeclaradas, publicación y revocación de credencial compartible. | USR-02–08. [Vistas](../../apps/usuarios/views.py), [formularios](../../apps/usuarios/forms.py), [modelos](../../apps/usuarios/models.py), [pruebas](../../apps/usuarios/tests.py). El feed, guardadas e historial del dashboard tienen propietarios propios. |
| Empresas | Registro de empresa y reclutador, consulta y edición del perfil y sus imágenes, panel con estado y métricas propias. | EMP-01–04. [Vistas](../../apps/empresas/views.py), [formularios](../../apps/empresas/forms.py), [modelos](../../apps/empresas/models.py), [servicios](../../apps/empresas/services.py), [pruebas del panel](../../apps/empresas/test_dashboard.py). |
| Convocatorias | Detalle, envío inicial y corrección/reenvío de una publicación por su reclutador, salida al medio de postulación, guardado, lectura de guardadas e historial. | CON-01–07. [Vistas](../../apps/convocatorias/views.py), [vistas de Empresas](../../apps/empresas/views.py), [interacciones](../../apps/convocatorias/interacciones.py), [validación](../../apps/convocatorias/services.py), [modelo](../../apps/convocatorias/models.py), [pruebas de usuario](../../apps/convocatorias/test_dashboard.py) y [flujo](../../apps/convocatorias/test_flujo.py). |
| Matching | Feed personalizado con filtro por tipo y orden elegido. La interfaz consume el resultado, los motivos y el porcentaje. | MAT-01. [Dashboard actual](../../apps/usuarios/views.py), [servicios](../../apps/matching/services.py) y [pruebas](../../apps/matching/tests.py). |
| Notificaciones | Centro de notificaciones con contador, vista de comunicados institucionales y marcado de lectura. | NOT-01–02. [Vistas](../../apps/notificaciones/views.py), [servicios](../../apps/notificaciones/services.py), [modelo](../../apps/notificaciones/models.py) y [pruebas](../../apps/notificaciones/tests.py). |
| Taxonomía | Catálogo de áreas, facultades, carreras activas y grupos afines para llenar selectores del perfil y de convocatorias. | TAX-01. [Modelos](../../apps/taxonomia/models.py), [expansión](../../apps/taxonomia/services.py), [pruebas](../../apps/taxonomia/tests.py). Los formularios actuales consultan estos datos del lado del servidor. |
| Core y administración | Datos públicos de portada, bandeja de moderación, detalle, decisión individual y aprobación en lote de convocatorias. | COR-01–05. [Vistas](../../apps/core/views.py), [servicios](../../apps/core/services.py), [flujo de convocatorias](../../apps/convocatorias/flujo.py), [pruebas del panel](../../apps/core/test_panel_admin.py). |
| Integraciones | Consulta de DNI durante el alta académica, con compatibilidad de la ruta usada por las plantillas actuales. | INT-01 e INT-LEG. [Ruta](../../conecta_unsa/urls.py), [vista](../../apps/integraciones/views.py), [adaptador](../../apps/integraciones/padron.py) y [pruebas](../../apps/integraciones/tests.py). |

## Contratos internos entre módulos

| Consumidor → propietario | Interfaz o responsabilidad actual | Límite |
| --- | --- | --- |
| Usuarios y filtros operativos → Taxonomía | `expandir(seleccion)` entrega un conjunto finito de carreras activas; los formularios persistentes trabajan con IDs de carrera. | Expansión y persistencia permanecen dentro del servidor. |
| Usuarios → Integraciones | `consultar_dni(dni) -> ResultadoPadron \| None`; alta de perfil revalida el DNI en el servidor y toma los datos académicos verificados. | El frontend consulta el indicador de validación. Acceso al padrón y eventual proveedor institucional quedan detrás del adaptador. |
| Matching → Core, Usuarios y Convocatorias | `ReglaElegibilidad`, perfil, preferencias, credenciales y convocatorias vigentes → elegibilidad, ranking y compatibilidad. | MAT-01 entrega la proyección. Las reglas y las puntuaciones se calculan en el servidor. |
| Empresas y Core → Convocatorias | Nivel 1, Nivel 2, semáforo, alertas y transiciones. El detalle también registra una interacción; los listados usan `guardadas_de` y `historial_de`. | El origen, la propiedad y los cambios de estado se fijan en el servidor. Caducidad queda en el comando `caducar_vencidas`. |
| Empresas → Matching y Convocatorias | `alcance(convocatoria)`, interacciones y agregados → panel de empresa. | EMP-04 entrega agregados propios. Alcance es la suma sobre convocatorias activas, y una persona puede contribuir a más de una convocatoria. |
| Convocatorias → Notificaciones | `notificar_observacion_convocatoria` al observar una convocatoria; puede faltar un reclutador vinculado. | El envío es efecto de una decisión de moderación y el buzón entrega el resultado al destinatario. |
| Notificaciones → Matching y correo | `feed`, exclusión de convocatorias ya enviadas, frecuencia `ninguna`, registro del resumen y envío por el backend de correo. | Generación y envío por comandos operativos; el frontend administra preferencias y consulta su buzón. La implementación actual usa el mismo proceso de envío para las frecuencias habilitadas. |
| Usuarios → Core y Empresas | Allowlist autoritativa al resolver el rol; asociación de reclutador asignada por Empresas. | Resolución de identidad en servidor. Los clientes reciben su rol, y los permisos se verifican en cada operación. |

## Operación que conserva sus canales actuales

- **Django Admin** (`/admin/`) conserva activación/rechazo de empresas, edición de taxonomía, configuración de elegibilidad, pesos y parámetros legales, allowlist, mantenimiento de datos y gestión operativa. El panel personalizado de moderación es el flujo con proyección REST en este bloque.
- **Google OAuth y restablecimiento de contraseña** conservan los flujos web de allauth. AUTH-02 canjea una sesión institucional verificada. Las entradas demo son utilidades locales para revisar el producto.
- **Páginas estáticas, PWA y ayuda** se sirven como contenido web. El código QR se puede generar a partir de la URL pública de la credencial. Las tareas de semillas, caducidad y envíos conservan sus comandos.
- **Roadmap 14–21** se considera referencia de requisitos. Funciones nuevas como requisitos de postulación estructurados, plantillas de convocatoria, alta desde el panel administrativo personalizado y agrupación de convocatorias similares quedan fuera de este inventario ejecutable. Las métricas y el filtro de vigencia que sí existen se incluyen.

La aplicación de `frontend/` consume las **33 operaciones versionadas** y conserva los flujos web de Google, recuperación, ayuda y Django Admin. La versión anterior de DNI sigue disponible para las plantillas existentes. [Frontend](../../frontend/README.md) · [Trazabilidad REST](../evidencias/practica-08/semana-3/operaciones-rest.md)
