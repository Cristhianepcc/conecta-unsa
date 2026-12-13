const CLAVE = "conecta-frontend-v3";
const SHELL = [
  "./", "./original.css", "./tailwind-3.4.17.js", "./tailwind-config.js", "./app.js", "./api.js", "./config.js",
  "./ui.js", "./marcado.js",
  "./paginas.js", "./empresa.js", "./ofertas.js", "./gestion.js", "./componentes-vista.js", "./layouts-vista.js",
  "./publico-vista.js", "./talento-vista.js", "./empresa-vista.js", "./gestion-vista.js",
  "./avisos.js", "./notificaciones-vista.js", "./informacion.js",
  "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./icon-512-maskable.png",
  "./logo-unsa.png", "./landing-pabello.jpg", "./campus.jpg",
].map((ruta) => new URL(ruta, self.location.href).href);

self.addEventListener("install", (evento) => {
  evento.waitUntil(caches.open(CLAVE).then((cache) => cache.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (evento) => {
  evento.waitUntil(caches.keys().then((claves) => Promise.all(
    claves.filter((clave) => clave !== CLAVE &&
      (clave.startsWith("conecta-frontend-") || /^conecta-unsa-v[12]$/.test(clave)))
      .map((clave) => caches.delete(clave)),
  )).then(() => self.clients.claim()));
});

self.addEventListener("fetch", (evento) => {
  const solicitud = evento.request;
  if (solicitud.method !== "GET" || solicitud.headers.has("Authorization")) return;
  if (!SHELL.includes(solicitud.url)) return;
  evento.respondWith(fetch(solicitud).catch(async () => {
    const cache = await caches.open(CLAVE);
    return (await cache.match(solicitud)) ?? Response.error();
  }));
});
