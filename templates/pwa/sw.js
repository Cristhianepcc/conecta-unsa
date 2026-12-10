/* El worker legacy solo conserva recursos estáticos públicos. */
const CACHE = "conecta-unsa-v2";
const APP_SHELL = ["/static/img/pwa/icon-192.png", "/static/img/pwa/icon-512.png"];

self.addEventListener("install", (evento) => {
  evento.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(APP_SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (evento) => {
  evento.waitUntil(caches.delete("conecta-unsa-v1").then(() => self.clients.claim()));
});

self.addEventListener("fetch", (evento) => {
  const solicitud = evento.request;
  const url = new URL(solicitud.url);
  if (solicitud.method !== "GET" || url.origin !== self.location.origin ||
      solicitud.headers.has("Authorization") || !APP_SHELL.includes(url.pathname) || url.search) return;
  evento.respondWith(caches.open(CACHE).then(async (cache) => (await cache.match(solicitud)) ?? fetch(solicitud)));
});
