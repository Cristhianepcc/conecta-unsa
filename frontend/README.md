# Frontend de CONECTA UNSA

La aplicación estática porta el HTML, la configuración Tailwind, las clases de utilidad, los componentes Alpine y los iconos Lucide de las plantillas originales. Conserva el layout público, el panel autenticado y la constancia pública. Los módulos `*-vista.js` contienen fragmentos específicos de esas vistas. `marcado.js` escapa texto y atributos y acepta únicamente controles creados por el frontend como marcado. Los consumidores de REST componen los datos en `paginas.js`, `ofertas.js`, `empresa.js`, `avisos.js` y `gestion.js`.

Las pantallas dinámicas se sirven en `/app/` y obtienen sus datos mediante `/api/v1/`. El montaje Django entrega el mismo HTML y los mismos recursos que un servidor estático. Las vistas HTML anteriores siguen disponibles en sus rutas originales durante la transición.

El tema y los estilos conservan Inter, la paleta, los formularios y los breakpoints de `SISTEMA-DISENO.md`. Tailwind 3.4.17 se sirve localmente con su licencia MIT e integridad SHA-384. Alpine 3.17.6 y Lucide 1.89.0 coinciden con las versiones que resolvieron los CDN de la referencia. Los CDN fijados entregan Alpine, Lucide, Inter y la biblioteca de QR. Ver la aplicación con el estilo y la interactividad completos requiere acceso a dichos CDN. El arranque local carece de una etapa de compilación. [Diseño](../SISTEMA-DISENO.md) · [Licencia de Tailwind](LICENCIA-TAILWIND.txt) · [Biblioteca de QR](https://github.com/kazuhikoarase/qrcode-generator/tree/master/js)

## Mismo origen

Usa la configuración versionada de `config.js`, con `API_BASE = "/api/v1/"`, y ejecuta `python manage.py runserver`. Abre `http://127.0.0.1:8000/app/`. En producción se puede servir el directorio en `/app/` mediante Django o un servidor estático y dirigir `/api/v1/`, `/frontend/`, `/accounts/`, `/admin/` y `/static/` al backend. Si se usan archivos subidos, conserva el montaje de medios del backend. Aplica HTTPS en producción.

## Orígenes separados

1. En una copia de `frontend/`, asigna `API_BASE = "http://127.0.0.1:8000/api/v1/"` en `config.js`.
2. Configura en Django `FRONTEND_ORIGINS=http://127.0.0.1:5173` y `FRONTEND_URL=http://127.0.0.1:5173/`. Arranca el backend en `127.0.0.1:8000`.
3. Sirve la copia con `python -m http.server 5173 --bind 127.0.0.1` y abre `http://127.0.0.1:5173/`.

Usa el mismo host y esquema en ambos puertos para que la política SameSite de las cookies permita el puente institucional. El backend autoriza solo los orígenes explícitos para CORS y CSRF. Para despliegues separados fuera del entorno local utiliza HTTPS y orígenes del mismo sitio. La configuración de Google/allauth se mantiene en el backend y usa su URL de callback.

## Sesión y compatibilidad

- La sesión de empresa usa JWT. El acceso con Google abre el flujo existente de allauth y canjea la sesión institucional verificada por JWT mediante una solicitud protegida con CSRF.
- Los tokens viven en memoria de la pestaña. Recargar la aplicación descarta el par. Una persona con sesión institucional vigente puede volver a canjearla desde «Tengo una sesión institucional iniciada». Una empresa vuelve a iniciar sesión con su cuenta.
- Las peticiones protegidas comparten una única renovación concurrente. Si la renovación devuelve 401, el cliente descarta la sesión y vuelve al inicio de sesión. El cierre solicita la revocación del refresh y elimina la sesión Django del puente.
- Las pantallas pueden enlazar a las páginas informativas, a la recuperación de contraseña, a Google/allauth y a Django Admin. Las operaciones de negocio migradas usan REST.
- El service worker conserva exclusivamente el shell y sus recursos públicos locales. Los datos dinámicos requieren conexión con el backend. Si se necesita inspeccionar el shell actualizado durante desarrollo, desregistra el worker desde las herramientas del navegador.

## Verificación

Las pruebas Selenium en `functional_tests/test_frontend_api.py` recorren las pantallas contra Django y PostgreSQL. Comprueban las peticiones por método y ruta, la persistencia de los cambios, la renovación de sesión y el menú móvil. `functional_tests/test_paridad_visual.py` captura la aplicación legacy y su adaptación con la misma fixture y registra los recursos que se solicitaron. [Revisión del Bloque 9](../docs/evidencias/practica-08/bloque-9/revision.md) · [Datos ausentes de la API](../docs/evidencias/practica-08/bloque-9/diferencias.md)
