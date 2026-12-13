# Frontend de CONECTA UNSA

La aplicación estática porta el HTML, la configuración Tailwind, las clases de utilidad, los componentes Alpine y los iconos Lucide de las plantillas originales. Conserva el layout público, el panel autenticado y la constancia pública. Los módulos `*-vista.js` contienen fragmentos específicos de esas vistas. `marcado.js` escapa texto y atributos y acepta únicamente controles creados por el frontend como marcado. Los consumidores de REST componen los datos en `paginas.js`, `ofertas.js`, `empresa.js`, `avisos.js` y `gestion.js`.

El shell se sirve en `/` y navega por rutas hash. Las pantallas obtienen sus datos de negocio desde `/api/v1/`. El montaje Django entrega los mismos recursos que puede publicar un servidor estático. `/app/` y las antiguas URLs de consulta disponen de redirecciones, incluida la credencial pública anteriormente compartida.

El tema y los estilos conservan Inter, la paleta, los formularios y los breakpoints de `SISTEMA-DISENO.md`. Tailwind 3.4.17 se sirve localmente con su licencia MIT e integridad SHA-384. Alpine 3.17.6 y Lucide 1.89.0 coinciden con las versiones que resolvieron los CDN de la referencia. Los CDN fijados entregan Alpine, Lucide, Inter y la biblioteca de QR. Ver la aplicación con el estilo y la interactividad completos requiere acceso a dichos CDN. El arranque local carece de una etapa de compilación. [Diseño](../SISTEMA-DISENO.md) · [Licencia de Tailwind](LICENCIA-TAILWIND.txt) · [Biblioteca de QR](https://github.com/kazuhikoarase/qrcode-generator/tree/master/js)

## Mismo origen

Con `API_BASE = "/api/v1/"` en `config.js`, inicia el entorno con `make dev` o `.\dev.ps1` y abre `http://127.0.0.1:8000/`. En producción se puede servir el directorio desde Django o un servidor estático. Si un servidor frontal comparte el origen, dirige `/api/v1/`, `/frontend/`, `/accounts/`, `/admin/`, `/static/` y `/media/` al backend. Aplica HTTPS en producción.

## Orígenes separados

1. En una copia de `frontend/`, asigna `API_BASE = "http://127.0.0.1:8000/api/v1/"` en `config.js`.
2. Configura en Django `FRONTEND_ORIGINS=http://127.0.0.1:5173` y `FRONTEND_URL=http://127.0.0.1:5173/`. En Compose estas variables se leen de `.env.compose`. Arranca el backend en `127.0.0.1:8000`.
3. Sirve la copia con `python -m http.server 5173 --bind 127.0.0.1` y abre `http://127.0.0.1:5173/`.

Usa el mismo host y esquema en ambos puertos para que la política SameSite de las cookies permita el puente institucional. El backend autoriza solo los orígenes explícitos para CORS y CSRF. Para despliegues separados fuera del entorno local utiliza HTTPS y orígenes del mismo sitio. La configuración de Google/allauth se mantiene en el backend y usa su URL de callback.

## Sesión y compatibilidad

- La sesión de empresa usa JWT. El acceso con Google abre el flujo existente de allauth y canjea la sesión institucional verificada por JWT mediante una solicitud protegida con CSRF.
- Los tokens viven en memoria de la pestaña. Recargar la aplicación descarta el par. Una persona con sesión institucional vigente puede volver a canjearla desde «Tengo una sesión institucional iniciada». Una empresa vuelve a iniciar sesión con su cuenta.
- Las peticiones protegidas comparten una única renovación concurrente. Si la renovación devuelve 401, el cliente descarta la sesión y vuelve al inicio de sesión. El cierre solicita la revocación del refresh y elimina la sesión Django del puente.
- Ayuda, términos y privacidad están en el shell. La recuperación de contraseña, Google/allauth y Django Admin se sirven desde el backend. La recuperación vuelve a la SPA tras el cambio de contraseña.
- El modo de demostración muestra el acceso para dos cuentas sembradas cuando están activos `DEBUG`, `DEMO_MODE` y `FRONTEND_DEMO_LOGIN`. El formulario pide la contraseña de demostración local y obtiene JWT por REST.
- El manifest y el service worker comparten el directorio del shell como alcance. El worker usa una lista explícita de archivos públicos y elimina cachés antiguas. Las solicitudes REST, OAuth, administración y medios quedan fuera de esa lista.

## Verificación

Selenium comprueba los recorridos, las solicitudes REST, la persistencia, la renovación y el menú móvil. `test_paridad_visual.py` captura el frontend definitivo con los datos sintéticos de la referencia visual cuando se define `FRONTEND_CAPTURAS`. [Pruebas de navegador](../functional_tests/test_frontend_api.py) · [Comparación histórica](../docs/evidencias/practica-08/bloque-10/comparacion-visual.md)
