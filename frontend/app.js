import { backend, cerrarSesion, cuentaActual } from "./api.js";
import { credencialPublica, google, inicio, login, perfil } from "./paginas.js";
import { dashboardEmpresa, editorConvocatoria, perfilEmpresa, registroEmpresa } from "./empresa.js";
import { detalle, feed, listaConvocatorias } from "./ofertas.js";
import { bandeja, notificaciones, revisar } from "./gestion.js";
import { aviso, bloque, el, enlace } from "./ui.js";

const contenido = document.querySelector("#contenido");
const navegacion = document.querySelector("#navegacion");
document.querySelector("#logo").src = backend("/static/img/LOGO_UNSA.png");
document.documentElement.style.setProperty("--hero", 'url("' + backend("/static/img/landing-pabello.jpg") + '")');
document.querySelector("#enlaces").append(
  enlace("Cómo funciona", backend("/como-funciona/")),
  enlace("Privacidad", backend("/privacidad/")),
  enlace("Términos", backend("/terminos/")),
);
document.querySelector(".salto").addEventListener("click", (evento) => {
  evento.preventDefault();
  contenido.focus();
});

const rutas = [
  [/^$/, null, inicio],
  [/^login$/, null, login],
  [/^google$/, null, google],
  [/^registro$/, null, registroEmpresa],
  [/^credenciales-publicas\/([\w-]+)$/, null, credencialPublica],
  [/^perfil$/, "egresado", perfil],
  [/^feed$/, "egresado", feed],
  [/^(guardadas|historial)$/, "egresado", listaConvocatorias],
  [/^empresa$/, "reclutador", dashboardEmpresa],
  [/^empresa\/perfil$/, "reclutador", perfilEmpresa],
  [/^empresa\/convocatorias\/(nueva|[1-9]\d*)$/, "reclutador", editorConvocatoria],
  [/^convocatorias\/([1-9]\d*)$/, "sesion", detalle],
  [/^(notificaciones|comunicados)$/, "sesion", notificaciones],
  [/^moderacion$/, "admin", bandeja],
  [/^moderacion\/([1-9]\d*)$/, "admin", revisar],
];
const porRol = {
  egresado: [["Mi perfil", "#/perfil"], ["Convocatorias", "#/feed"], ["Guardadas", "#/guardadas"], ["Historial", "#/historial"]],
  reclutador: [["Dashboard", "#/empresa"], ["Perfil de empresa", "#/empresa/perfil"]],
  admin: [["Moderación", "#/moderacion"], ["Django Admin", backend("/admin/")]],
};
let paginaActiva = 0;
let mensajeSesion = "";

function irALogin(mensaje) {
  mensajeSesion = mensaje;
  if (location.hash === "#/login") void renderizar();
  else location.hash = "/login";
}

function actualizarNavegacion(cuenta) {
  const rol = cuenta?.rol;
  navegacion.replaceChildren(
    enlace("Inicio", "#/"), enlace("Convocatorias", rol === "egresado" ? "#/feed" : "#/"),
    enlace("Empresas", rol === "reclutador" ? "#/empresa" : "#/registro"),
    enlace("Cómo funciona", backend("/como-funciona/")),
    cuenta ? el("button", { type: "button", class: "boton", onclick: async (evento) => {
      evento.currentTarget.disabled = true;
      try {
        await cerrarSesion();
        irALogin("Sesión cerrada.");
      } catch {
        irALogin("Sesión descartada en esta pantalla. Vuelve a conectarte para confirmar el cierre en el servidor.");
      }
    } }, "Cerrar sesión") : enlace("Iniciar sesión", "#/login", "boton"),
  );
}

function mostrar(nodos, cuenta, privada, ruta) {
  const mensaje = mensajeSesion && ruta === "login" ? aviso(mensajeSesion) : null;
  if (mensaje) mensajeSesion = "";
  if (!privada || !cuenta) {
    contenido.replaceChildren(...[mensaje, ...[nodos].flat()].filter(Boolean));
    return;
  }
  const enlaces = [...(porRol[cuenta.rol] ?? []), ["Notificaciones", "#/notificaciones"], ["Comunicados", "#/comunicados"]];
  const menu = el("nav", { class: "lateral", "aria-label": "Área de trabajo" }, enlaces.map(([texto, destino]) =>
    el("a", { href: destino, "aria-current": destino === "#/" + ruta ? "page" : null }, texto)));
  contenido.replaceChildren(bloque("div", "ancho workspace", menu, bloque("section", "area", nodos)));
}

async function renderizar() {
  const nro = ++paginaActiva;
  const ruta = location.hash.replace(/^#\/?/, "").replace(/\/+$/, "");
  const cuenta = cuentaActual();
  actualizarNavegacion(cuenta);
  const encontrada = rutas.find(([patron]) => patron.test(ruta));
  if (!encontrada) {
    contenido.removeAttribute("aria-busy");
    mostrar(bloque("section", "ancho seccion", aviso("Pantalla no encontrada.", true), enlace("Volver al inicio", "#/")), cuenta, false, ruta);
    return;
  }
  const [patron, rol, pagina] = encontrada;
  if (rol && (!cuenta || (rol !== "sesion" && cuenta.rol !== rol))) {
    contenido.removeAttribute("aria-busy");
    mostrar(bloque("section", "ancho seccion", aviso("Esta pantalla requiere los permisos de su área.", true),
      enlace(cuenta ? "Volver al inicio" : "Iniciar sesión", cuenta ? "#/" : "#/login", "boton")), cuenta, false, ruta);
    return;
  }
  contenido.setAttribute("aria-busy", "true");
  contenido.replaceChildren(bloque("div", "ancho seccion", aviso("Cargando…")));
  try {
    const vista = await pagina({ cuenta, ruta, id: ruta.match(patron)[1], refrescar: renderizar });
    if (nro === paginaActiva) mostrar(vista, cuenta, !!rol, ruta);
  } catch (error) {
    if (nro !== paginaActiva) return;
    mostrar(bloque("section", "ancho seccion", aviso(error.message, true),
      el("button", { type: "button", class: "boton secundario", onclick: renderizar }, "Volver a intentar")),
    cuenta, !!rol, ruta);
  } finally {
    if (nro === paginaActiva) contenido.removeAttribute("aria-busy");
  }
}

window.addEventListener("hashchange", renderizar);
window.addEventListener("sesion-caducada", () => irALogin("La sesión ha vencido. Vuelve a iniciar sesión."));
if ("serviceWorker" in navigator) navigator.serviceWorker.register("./sw.js").catch(() => undefined);
void renderizar();
