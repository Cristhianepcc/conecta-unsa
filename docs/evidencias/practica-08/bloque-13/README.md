# Retiro de las vistas de negocio de Django

El frontend estático de negocio responde en `/` y ejecuta sus operaciones a través de las [36 rutas y métodos REST](operaciones.md). Django sigue desplegando el monolito modular y sirviendo la infraestructura de autenticación, la administración técnica, los archivos estáticos y los medios.

## Auditoría de dependencias

| Componente | Clasificación y decisión |
| --- | --- |
| URLs, vistas, plantillas, contexto de campana y formularios HTML de negocio | Exclusivos de la presentación retirada. Se quitaron los ocho módulos de URLs y sus vistas, plantillas HTML de negocio y PWA, decoradores de sesión de las vistas, adaptadores de editor y perfil y composición HTML de Talento y detalle. `/app/` y las antiguas URLs de consulta ahora tienen redirecciones `GET`, incluidas las credenciales compartidas. Las rutas de escritura antiguas se retiraron. |
| Guía, ayuda, privacidad y términos | Parte del frontend principal. Se trasladó su contenido a `frontend/informacion.js`. Ayuda conserva el ámbito de talento en la navegación y las páginas legales son públicas. |
| Consentimiento, validación, reglas de publicación, afinidad, transiciones, avisos y consultas | Casos de uso compartidos y vigentes. Se conservaron los modelos, FK, migraciones, reglas de dominio, composición de portada y panel empresarial, y transacción de observación y aviso. La API conserva la validación atómica al publicar y corregir. Los borradores ya existentes permanecen en la base. |
| Catálogo del formulario Admin y validación de empresa | Necesarios para backend. El formulario de Django Admin preserva la edición de carreras por ID. Los formularios de Empresa se conservan como validadores de los datos y archivos multipart usados por REST. |
| Contraseñas, OAuth y autorización | `/accounts/` mantiene los tokens de recuperación de allauth y el callback Google. `/frontend/seguridad/` y `/frontend/continuar/` preservan el puente CSRF y el retorno al origen permitido. Django Admin usa su sesión técnica. |
| Credencial pública y avisos persistidos | La credencial conserva el slug y la revocación. Las URLs antiguas redirigen a la pantalla de la SPA y los avisos previos traducen sus enlaces a rutas hash. Los eventos nuevos emiten enlaces que el shell puede abrir en su propio origen. |
| Recursos públicos y PWA | Los módulos, estilos y activos de la SPA conservan el diseño. Se retiraron los iconos duplicados de la PWA y se trasladó el icono maskable al frontend. El worker de alcance raíz limpia las cachés antiguas y el shell desregistra el alcance `/app/`. Se conservan los activos corporativos públicos usados en tarjetas, selección y datos. |
| Infraestructura | El healthcheck y el comando de arranque solicitan la raíz y la API. El arranque comprueba además el módulo JavaScript. Compose, Dockerfile, Jenkins y Railway mantienen los mismos servicios, contenido de imágenes, tareas de migración y persistencia. |

Los archivos de la interfaz anterior y su comparación reproducible se pueden consultar en la revisión previa `0c973d9`. El [inventario de retiro](retiro.json) enumera las rutas eliminadas y los dos traslados. [Evidencias históricas de paridad](../bloque-10/comparacion-visual.md)

## Contratos

- **AUTH-05** emite JWT para dos identidades sintéticas sembradas y con contraseña. Exige `DEBUG`, `DEMO_MODE` y `FRONTEND_DEMO_LOGIN`, cuenta activa, identidad y rol esperados. La cuenta de moderación sigue dependiendo de la allowlist. El adaptador rechaza cuentas técnicas con privilegios y la renovación o el uso de los tokens de esas identidades queda denegado si se deshabilita el acceso demo.
- **COR-01** agrega `demo_habilitada` para presentar la entrada de demostración. La empresa de ejemplo conserva el acceso por AUTH-01.
- **INT-01** concentra la consulta de DNI con JWT. Las comprobaciones de coincidencia, formato, ausencia y permisos se cubren con el contrato v1. Se retiraron los cinco casos del adaptador por sesión y se añadieron al set vigente los casos de DNI ausente y de petición sin JWT. [Gherkin histórico](dni-legacy.feature)
- **Recuperación** conserva la vista técnica y los correos de allauth. El usuario vuelve al login de la SPA tras confirmar la contraseña.

## Migración de pruebas

| Pruebas anteriores | Cobertura vigente |
| --- | --- |
| Vistas de panel empresarial, feed, convocatorias y moderación con sesión | Las pruebas de listados, afinidad, alcance, roles, consulta, publicación, corrección, postulación y persistencia se migraron a REST y sus casos de uso. Las pruebas de borrador ahora verifican el comportamiento atómico del contrato aprobado. |
| Login por rol, perfil, consentimiento, preferencias y credenciales | Se conservan las pruebas de reglas de rol y destino. Las de formularios y pantallas se sustituyen por los casos REST y los recorridos Selenium. Se incorporan los casos de demo, recuperación, redirecciones y archivos PWA. |
| Registro HTML, tablero y perfil con imágenes | Registro, unicidad, rollback del vínculo, completitud y cargas multipart se verifican mediante API o frontend. Selenium recorre registro válido e inválido. |
| Buzón leído automáticamente al abrirlo | Se retiran aserciones exclusivas del comportamiento antiguo. REST verifica el filtrado por canal, la lectura explícita, el aislamiento por cuenta y los conteos. |
| Comparación ejecutable de dos implementaciones | Se conserva la referencia capturada de la SPA anterior con la misma fixture y se ejecuta la captura exclusivamente en la versión actual. Selenium comprueba además el origen independiente. |

[Verificación y comparación visual](validaciones.md)
