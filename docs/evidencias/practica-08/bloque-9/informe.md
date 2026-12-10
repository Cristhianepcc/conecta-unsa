# Bloque 9 · Recuperación del frontend original

La presentación independiente conserva las estructuras de portada, acceso, perfil, oportunidades, empresas, avisos y moderación de `66053b2`. Las vistas HTML de esa referencia coinciden con las conservadas en `development`. El frontend sirve sus pantallas desde `/app/` o desde un origen estático autorizado.

## Código trasladado y adaptado

| Área | Fuentes reutilizadas | Cambio técnico |
| --- | --- | --- |
| Fundamentos | `templates/base.html`, configuración Tailwind, tokens institucionales, Inter, CSS complementario y archivos de marca. | Tailwind 3.4.17 se sirve localmente con SRI y bytes conservados por Git. Alpine y Lucide usan las versiones verificadas en la referencia. |
| Layouts y componentes | `dashboard_base.html`, los tres menús de rol, enlace activo, barra institucional, campana, parcial de oportunidad, indicadores, alertas, botones y controles de empresa. | Fragmentos de presentación estáticos, reutilizados por pantalla. Las expresiones Alpine usan el estado visual del navegador. |
| Portada y acceso | `core/home.html`, `usuarios/login.html`, `empresas/registro.html` y la confirmación. | COR-01, AUTH y EMP-01 alimentan el HTML adaptado. La procedencia Google y el puente CSRF conservan su flujo. |
| Egresado y convocatorias | Alta, perfil, credencial privada y pública, panel, guardadas, historial y detalle. | Catálogo, oportunidades, credenciales, estados y acciones se obtienen de las operaciones USR, TAX, INT, MAT y CON. |
| Empresas | Dashboard, perfil y sus imágenes, publicación y corrección, formulario y panel de transparencia. | EMP, CON y TAX suministran datos. El editor usa el último puntaje confirmado, cuando existe. |
| Notificaciones y administración | Campana, buzones, cola, métricas, filtros, detalle y alertas de moderación. | NOT y COR sustituyen formularios y contexto de Django. La lectura explícita y las transiciones siguen el contrato. |

`frontend/api.js` y `frontend/config.js` conservan su contenido. El cliente sigue administrando JWT en memoria, renovación concurrente, CSRF, multipart y revocación. `frontend/app.js` compone los layouts y administra rutas y envíos. `frontend/marcado.js` y `frontend/ui.js` adaptan los controles y escapan el contenido dinámico. Las vistas incluyen comentarios con sus archivos originales para poder cotejarlas. El código de compatibilidad Django se limita a registrar los archivos públicos en el montaje `/app/`.

El CSS de 515 líneas de la primera adaptación se retiró. Los siete grupos de fragmentos contienen aproximadamente 3 700 líneas, principalmente markup y clases trasladadas de las plantillas. Esa cifra incluye sustituciones de tags de Django por expresiones, no una segunda base de lógica de negocio. La distribución de Tailwind se registra como dependencia externa y no forma parte de las líneas de aplicación nuevas.

## Verificación

- La suite de PostgreSQL 16.16 incluye arquitectura, JWT, API, regresión legacy y Selenium de los flujos desacoplados, apertura del menú móvil y canje desde otro origen. Las capturas usan un usuario institucional sintético finalizado mediante allauth.
- Newman repite los 70 escenarios y sus 140 aserciones. Los resultados por caso coinciden con la semana 3.
- Se cotejaron las 33 operaciones de OpenAPI regenerado y las comprobaciones de Django y Git. La comparación de Git confirma la preservación de aplicaciones, modelos, migraciones, rutas REST, contratos, OpenAPI y cliente de autenticación.
- El dossier conserva 38 pares de capturas a dos tamaños, con archivos originales, láminas lado a lado, matriz de rutas y un inventario HTTP sin credenciales ni cuerpos.

[Resultados](reportes/resultados.json) · [Newman](reportes/newman.json) · [Trazas Selenium](reportes/http-recorridos.json) · [Trazas de capturas](reportes/http-capturas-rest.json)

## Revisión del propietario

El Bloque 9 se publica para revisión visual. Además de los campos ausentes del contrato, permanecen las diferencias deliberadas del canje institucional, el marcado explícito de avisos y las etiquetas de la constancia pública, que describen su estado de publicación. Las políticas de negocio se mantienen bajo control del servidor.

[Matriz de pantallas](matriz.md) · [Comparaciones](comparacion-visual.md) · [Datos y decisiones pendientes](diferencias.md) · [Instrucciones de revisión](revision.md)

## Historial

| Commit | Grupo |
| --- | --- |
| `101a3ae` | Tokens visuales, estilos y recursos institucionales |
| `6a94321` | Layouts, parciales y distribución de Tailwind |
| `a0ad16a` | Portada, acceso y registro |
| `022c085` | Egresados, perfiles, credenciales y oportunidades |
| `e40cf84` | Panel y formularios empresariales |
| `f74f0ca` | Campana, bandeja y comunicados |
| `0558c05` | Bandeja y revisión administrativa |
| `9d566c1` | Integración en el shell estático y navegación REST |
| `0ef0d3d` | Ajuste visual de consentimiento y constancia |
| `e44f6db` | Capturas reproducibles y pruebas funcionales |

[Historial de la rama](https://github.com/Cristhianepcc/conecta-unsa/commits/refactor/frontend-paridad-visual/)
