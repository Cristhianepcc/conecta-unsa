# Matriz de pantallas y plantillas

## Rutas funcionales

| Ruta original | Plantilla | Layout | Datos y lecturas | Acciones y escrituras | Frontend | Diferencia o dato ausente |
| --- | --- | --- | --- | --- | --- | --- |
| `/` | `core/home.html` | Público | Métricas, categorías, destacadas y resumen. COR-01. | Los anuncios privados se abren en detalle después de autenticación. | `#/` | Logos, salarios y fechas de publicación de las destacadas. |
| `/usuarios/login/` | `usuarios/login.html` | Acceso a pantalla completa | Dos puertas. Perfil de sesión por AUTH/USR. | AUTH-01, AUTH-02 y puente OAuth. Recuperación en allauth. | `#/login` | El acceso demo legacy y su texto sobre Gmail permanecen en la vista legacy. |
| `/empresas/registro/` | `empresas/registro.html` | Público | Formulario local y códigos de validación. | EMP-01 JSON o multipart. | `#/registro` | — |
| `/empresas/registro/exito/` | `empresas/registro_exito.html` | Público | Confirmación derivada de EMP-01. | Navegar a inicio de sesión. | `#/registro/exito` | La cuenta pendiente puede entrar al panel limitado. |
| `/usuarios/completar-perfil/` | `usuarios/completar_perfil.html` | Público autenticado | USR-02 y TAX-01. | Consentimientos y validación INT-01. Alta por USR-03. | `#/perfil` | Se conserva INT-LEG exclusivamente para HTML. |
| `/usuarios/dashboard/` | `usuarios/dashboard.html` | Dashboard | MAT-01, USR-02 y TAX-01. | Filtros MAT-01, guardado CON-05 y ficha CON-01. | `#/feed` | USR-01 carece del nombre privado. Empresa y salario llegan resumidos. |
| `/usuarios/perfil/` | `usuarios/perfil.html` | Dashboard | USR-02 y TAX-01. | USR-04, USR-05 y USR-06. | `#/perfil` | Carrera y estado institucional verificado de solo lectura. |
| `/usuarios/perfil/credencial-publica/` | `usuarios/credencial_config.html` | Dashboard | USR-02 y visibilidad del perfil. | USR-07, traslado a USR-08 y copia del enlace. | `#/credencial` | URL hash de la aplicación independiente. |
| `/usuarios/credencial/<slug>/` | `usuarios/credencial_publica.html` | Constancia | USR-08. | QR de la URL pública, compartir, impresión. | `#/credenciales-publicas/<slug>` | Código de verificación, alta y sello de verificación. |
| `/convocatorias/<id>/` | `convocatorias/detalle.html` | Dashboard | CON-01 y TAX-01. | CON-04 para recibir destino seguro y CON-05 para fijar estado deseado. | `#/convocatorias/<id>` | Logo/banner y nombre legal. El contacto no se publica en CON-01. |
| `/usuarios/guardadas/` | `usuarios/guardadas.html` | Dashboard | CON-06 y composición con MAT-01. | CON-05, navegación por CON-01. | `#/guardadas` | Mat-01 solo aporta afinidad de las recomendaciones disponibles. |
| `/usuarios/historial/` | `usuarios/historial.html` | Dashboard | CON-07, CON-06 y composición con MAT-01. | CON-05, navegación por CON-01. | `#/historial` | Afinidad de filas históricas fuera de MAT-01. |
| `/empresas/dashboard/` | `empresas/dashboard.html` | Dashboard | EMP-04 y NOT-01. | Filtros de presentación y navegación a EMP/CON. | `#/empresa` | Comentario de revisión y desglose por convocatoria. |
| `/empresas/perfil/` | `empresas/editar_perfil.html` | Dashboard | EMP-02 y completitud de EMP-04. | EMP-03 JSON o multipart y eliminación autorizada de imágenes. | `#/empresa/perfil` | — |
| `/empresas/publicar/` | `empresas/publicar.html` | Dashboard | EMP-02 y TAX-01 para el formulario. | Enviar CON-02. | `#/empresa/convocatorias/nueva` | Desglose previo y proyección en vivo de transparencia. |
| `/empresas/convocatoria/<id>/editar/` | `empresas/editar.html` | Dashboard | CON-01, EMP-02 y TAX-01. Mensajes de revisión en NOT-01. | Editar y reenviar CON-03. | `#/empresa/convocatorias/<id>` | Contacto existente y comentario de moderación ausentes de CON-01. |
| `/notificaciones/` | `notificaciones/lista.html` | Dashboard | NOT-01. | Lectura explícita NOT-02 y enlaces a recursos. | `#/notificaciones` | El HTML anterior marcaba al abrir, REST mantiene GET sin escritura. |
| `/notificaciones/institucionales/` | `notificaciones/institucionales.html` | Dashboard | NOT-01 con canal institucional. | NOT-02 con IDs del canal visible. | `#/comunicados` | El marcado se mantiene como operación explícita. |
| `/panel-admin/` | `core/panel_admin.html` | Dashboard | COR-02 y NOT-01 para campana. | COR-04 y COR-05. Django Admin para configuración. | `#/moderacion` | El lote solo selecciona pendientes sin alertas. |
| `/panel-admin/convocatoria/<id>/` | `core/revisar.html` | Dashboard | COR-03 y TAX-01 para nombres de carreras. | COR-04. El servidor aplica las transiciones y su transacción de observación. | `#/moderacion/<id>` | Razón social completa, RUC, web y metadatos de duplicados. |

Las rutas de la tabla son las de negocio y presentación de la aplicación. La confirmación de registro forma parte del flujo de alta. La matriz contiene 20 rutas y la captura principal incluye 19 estados iniciales. Las peticiones técnicas de OAuth/CSRF, archivos estáticos y el acceso a Django Admin conservan sus rutas. Los formularios y las vistas originales de Django siguen disponibles respectivamente bajo sus URLs anteriores y `/`.

## Clasificación de las 50 plantillas HTML y dos archivos de texto

| Fuente | Tipo | Uso en el frontend independiente |
| --- | --- | --- |
| `account/messages/logged_out.txt` | Mensaje de allauth | Infraestructura de cierre Django. |
| `base.html` | Layout | Metadatos, header y footer públicos. |
| `convocatorias/_form.html` | Formulario reutilizable | Publicar y editar convocatorias. |
| `convocatorias/_oportunidad.html` | Parcial reutilizable | Consumidores legacy: historial.html, guardadas.html, dashboard.html. |
| `convocatorias/_panel_transparencia.html` | Parcial reutilizable | Consumidores legacy: publicar.html, editar.html. |
| `convocatorias/_tarjeta.html` | Parcial alternativo | Catalogado. El diseño activo usa los componentes de valor granate y oportunidad. |
| `convocatorias/_transparencia.html` | Parcial reutilizable | Consumidores legacy: _tarjeta.html, _oportunidad.html, detalle.html, revisar.html, dashboard.html. |
| `convocatorias/_tri_estado.html` | Formulario reutilizable | Publicar y editar convocatorias. |
| `convocatorias/detalle.html` | Pantalla | #/convocatorias/<id> |
| `core/_alerta_badge.html` | Parcial reutilizable | Consumidores legacy: panel_admin.html. |
| `core/_beneficio.html` | Parcial reutilizable | Consumidores legacy: home.html. |
| `core/_chip_filtro.html` | Parcial reutilizable | Consumidores legacy: panel_admin.html. |
| `core/_dato.html` | Parcial reutilizable | Consumidores legacy: revisar.html. |
| `core/_sidebar_admin.html` | Parcial reutilizable | Consumidores legacy: _sidebar_por_rol.html, panel_admin.html, revisar.html. |
| `core/_valor_granate.html` | Parcial reutilizable | Consumidores legacy: home.html. |
| `core/_valor.html` | Parcial alternativo | Catalogado. El diseño activo usa los componentes de valor granate y oportunidad. |
| `core/como_funciona.html` | Informativa | Navegación informativa a /como-funciona/ |
| `core/home.html` | Pantalla | #/ |
| `core/panel_admin.html` | Pantalla | #/moderacion |
| `core/privacidad.html` | Informativa | Navegación informativa a /privacidad/ |
| `core/revisar.html` | Pantalla | #/moderacion/<id> |
| `core/terminos.html` | Informativa | Navegación informativa a /terminos/ |
| `dashboard_base.html` | Layout | Sidebar, topbar, menú móvil, overlay y bloque institucional. |
| `empresas/_delta.html` | Parcial reutilizable | Consumidores legacy: dashboard.html. |
| `empresas/_estado_badge.html` | Parcial reutilizable | Consumidores legacy: revisar.html, dashboard.html. |
| `empresas/_fecha_limite.html` | Parcial reutilizable | Consumidores legacy: dashboard.html. |
| `empresas/_sidebar_empresa.html` | Parcial reutilizable | Consumidores legacy: _sidebar_por_rol.html, publicar.html, editar_perfil.html, editar.html, dashboard.html. |
| `empresas/dashboard.html` | Pantalla | #/empresa |
| `empresas/editar_perfil.html` | Pantalla | #/empresa/perfil |
| `empresas/editar.html` | Pantalla | #/empresa/convocatorias/<id> |
| `empresas/publicar.html` | Pantalla | #/empresa/convocatorias/nueva |
| `empresas/registro_exito.html` | Pantalla | #/registro/exito |
| `empresas/registro.html` | Pantalla | #/registro |
| `notificaciones/_campana.html` | Parcial reutilizable | Consumidores legacy: dashboard_base.html, base.html, _campana.html. |
| `notificaciones/_fila.html` | Parcial reutilizable | Consumidores legacy: _campana.html, dashboard.html. |
| `notificaciones/institucionales.html` | Pantalla | #/comunicados |
| `notificaciones/lista.html` | Pantalla | #/notificaciones |
| `notificaciones/resumen_email.html` | Correo | Envío Django fuera del navegador. |
| `notificaciones/resumen_email.txt` | Correo | Envío Django fuera del navegador. |
| `partials/_sidebar_link.html` | Parcial reutilizable | Consumidores legacy: _sidebar_egresado.html, _sidebar_admin.html, _sidebar_empresa.html. |
| `partials/_sidebar_por_rol.html` | Parcial reutilizable | Consumidores legacy: detalle.html, institucionales.html, lista.html. |
| `usuarios/_sidebar_egresado.html` | Parcial reutilizable | Consumidores legacy: _sidebar_por_rol.html, perfil.html, historial.html, guardadas.html, dashboard.html. |
| `usuarios/_valor_login.html` | Parcial reutilizable | Consumidores legacy: login.html. |
| `usuarios/ayuda.html` | Informativa | Navegación informativa a /usuarios/ayuda/ |
| `usuarios/completar_perfil.html` | Pantalla | #/perfil |
| `usuarios/credencial_config.html` | Pantalla | #/credencial |
| `usuarios/credencial_publica.html` | Pantalla | #/credenciales-publicas/<slug> |
| `usuarios/dashboard.html` | Pantalla | #/feed |
| `usuarios/guardadas.html` | Pantalla | #/guardadas |
| `usuarios/historial.html` | Pantalla | #/historial |
| `usuarios/login.html` | Pantalla | #/login |
| `usuarios/perfil.html` | Pantalla | #/perfil |

## Recursos revisados

- `static/img/LOGO_UNSA.png`, `landing-pabello.jpg` y `campus.jpg` se conservan como archivos estáticos de marca. Los iconos PWA proceden de `static/img/pwa/`.
- Los medios de empresa conservan su canal estático original, cuando la operación correspondiente devuelve una URL. `static/img/empresas/` permanece disponible para las vistas anteriores. Las imágenes privadas necesitan su canal autorizado por el backend.
- `templates/pwa/` mantiene el manifest y el worker legacy. El worker de `frontend/` guarda solo archivos públicos del shell.
- Se cotejaron `paginas/`, `paginas.md`, `SISTEMA-DISENO.md`, `branding.md` y `landing-audit.md`. Las capturas del flujo funcional prevalecen si un mockup difiere de la aplicación.

[Auditoría](auditoria.md) · [Datos ausentes y decisiones](diferencias.md)
