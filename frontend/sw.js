const CLAVE = "conecta-frontend-v1";
const SHELL = ["./", "./estilos.css", "./app.js", "./api.js", "./config.js", "./ui.js", "./paginas.js",
  "./empresa.js", "./ofertas.js", "./gestion.js", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png"].map((ruta) => new URL(ruta, self.location.href).href);

self.addEventListener("install", (evento) => {
  evento.waitUntil(caches.open(CLAVE).then((cache) => cache.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (evento) => {
  evento.waitUntil(caches.keys().then((claves) => Promise.all(
    claves.filter((clave) => clave.startsWith("conecta-frontend-") && clave !== CLAVE)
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
