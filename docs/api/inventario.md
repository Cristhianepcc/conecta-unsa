# Inventario funcional de CONECTA UNSA

Las 36 operaciones de negocio bajo `/api/v1/` sustentan el frontend principal. Los identificadores permiten consultar campos, permisos y respuestas en el [contrato REST](contratos-v1.md).

| Módulo | Funcionalidad | Contratos y adaptadores |
| --- | --- | --- |
| Autenticación | Acceso de empresas, canje institucional, renovación, revocación y acceso a dos cuentas sintéticas en desarrollo. | AUTH-01–05. [Adaptadores](../../conecta_unsa/api/autenticacion.py) |
| Usuarios | Consentimiento y alta académica, perfil, preferencias, credenciales propias y publicación o revocación de la credencial pública. | USR-01–08. [Identidad](../../conecta_unsa/api/autenticacion.py) · [Talento](../../conecta_unsa/api/usuarios.py) |
| Empresas | Registro del reclutador y empresa, perfil con imágenes y panel con estado, métricas, observaciones y transparencia. | EMP-01–04. [Adaptadores](../../conecta_unsa/api/empresas.py) |
| Convocatorias | Detalle, publicación, corrección/reenvío, medio de postulación, guardado, historial, edición privada y cálculo de borrador. | CON-01–09. [Adaptadores](../../conecta_unsa/api/convocatorias.py) |
| Matching | Feed filtrable, afinidad, compatibilidad y motivos. | MAT-01. [Adaptador](../../conecta_unsa/api/matching.py) |
| Notificaciones | Buzón, comunicados, contadores y marcado de lectura. | NOT-01–02. [Adaptadores](../../conecta_unsa/api/notificaciones.py) |
| Taxonomía | Áreas, facultades, carreras activas y grupos afines. | TAX-01. [Adaptadores](../../conecta_unsa/api/catalogos.py) |
| Core y moderación | Portada pública y bandera de demo, bandeja, revisión individual y aprobación en lote. | COR-01–05. [Adaptadores](../../conecta_unsa/api/core.py) |
| Integraciones | Consulta del padrón sintético por DNI durante el alta académica con JWT y rol de egresado. | INT-01. [Adaptadores](../../conecta_unsa/api/catalogos.py) |

## Contratos internos entre módulos

| Consumidor → propietario | Interfaz o responsabilidad actual | Límite |
| --- | --- | --- |
| Usuarios y filtros operativos → Taxonomía | `expandir(seleccion)` entrega un conjunto finito de carreras activas; los formularios persistentes trabajan con IDs de carrera. | Expansión y persistencia permanecen dentro del servidor. |
| Usuarios → Integraciones | `consultar_dni(dni) -> ResultadoPadron \| None`; alta de perfil revalida el DNI en el servidor y toma los datos académicos verificados. | El frontend consulta el indicador de validación. Acceso al padrón y eventual proveedor institucional quedan detrás del adaptador. |
| Matching → Core, Usuarios y Convocatorias | `ReglaElegibilidad`, perfil, preferencias, credenciales y convocatorias vigentes → elegibilidad, ranking y compatibilidad. | MAT-01 entrega la proyección. Las reglas y las puntuaciones se calculan en el servidor. |
| Empresas y Core → Convocatorias | Nivel 1, Nivel 2, semáforo, alertas y transiciones. El detalle también registra una interacción; los listados usan `guardadas_de` y `historial_de`. | El origen, la propiedad y los cambios de estado se fijan en el servidor. Caducidad queda en el comando `caducar_vencidas`. |
| Empresas → Matching y Convocatorias | `alcance(convocatoria)`, interacciones y agregados → panel de empresa. | EMP-04 entrega agregados propios. Alcance es la suma sobre convocatorias activas, y una persona puede contribuir a más de una convocatoria. |
| Composición de moderación → Convocatorias y Notificaciones | `crear_aviso_observacion` al observar una convocatoria; puede faltar un reclutador vinculado. | El envío es efecto de una decisión de moderación y el buzón entrega el resultado al destinatario. |
| Notificaciones → Matching y correo | `feed`, exclusión de convocatorias ya enviadas, frecuencia `ninguna`, registro del resumen y envío por el backend de correo. | Generación y envío por comandos operativos; el frontend administra preferencias y consulta su buzón. La implementación actual usa el mismo proceso de envío para las frecuencias habilitadas. |
| Usuarios → Core y Empresas | Allowlist autoritativa al resolver el rol; asociación de reclutador asignada por Empresas. | Resolución de identidad en servidor. Los clientes reciben su rol, y los permisos se verifican en cada operación. |

## Infraestructura web

- `/admin/` conserva activación y rechazo de empresas, catálogo, elegibilidad, pesos, parámetros, allowlist y administración del modelo.
- `/accounts/` mantiene OAuth y recuperación de contraseña mediante allauth. AUTH-02 canjea una sesión institucional verificada. AUTH-05 autentica cuentas de demostración con contraseña en el entorno habilitado.
- La SPA sirve portada, ayuda, privacidad, términos, credencial y PWA. Las antiguas URLs de consulta redirigen a rutas hash. El endpoint anterior de DNI fue retirado y sus casos relevantes se ejecutan contra INT-01.
- Los comandos de semillas, caducidad y resúmenes se mantienen como tareas del backend.
