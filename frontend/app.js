import { api, cerrarSesion, cuentaActual } from "./api.js";
import { credencialPropia, credencialPublica, google, inicio, login, perfil, perfilDni, ubicacion } from "./paginas.js";
import { dashboardEmpresa, editorConvocatoria, formConvocatoria, perfilEmpresa, registroEmpresa, registroExito } from "./empresa.js";
import { detalle, feed, listaConvocatorias } from "./ofertas.js";
import { avisoVista, notificaciones } from "./avisos.js";
import { bandeja, revisar } from "./gestion.js";
import { ayuda, informacion } from "./informacion.js";
import { aviso, registrarError } from "./ui.js";
import { html, texto } from "./marcado.js";
import { v_partials_sidebar_por_rol } from "./componentes-vista.js";
import {
  v_base_footer, v_base_header, v_dashboard_base_content,
  v_usuarios_credencial_publica_footer, v_usuarios_credencial_publica_header,
} from "./layouts-vista.js";

const raiz = document.querySelector("#aplicacion");
const rutas = [
  [/^$/, null, inicio],
  [/^login$/, null, login],
  [/^google$/, null, google],
  [/^registro$/, null, registroEmpresa],
  [/^registro\/exito$/, null, registroExito],
  [/^(como-funciona|privacidad|terminos)$/, null, informacion],
  [/^credenciales-publicas\/([\w-]+)$/, null, credencialPublica],
  [/^perfil$/, "egresado", perfil],
  [/^credencial$/, "egresado", credencialPropia],
  [/^feed$/, "egresado", feed],
  [/^ayuda$/, "egresado", ayuda],
  [/^(guardadas|historial)$/, "egresado", listaConvocatorias],
  [/^empresa$/, "reclutador", dashboardEmpresa],
  [/^empresa\/perfil$/, "reclutador", perfilEmpresa],
  [/^empresa\/convocatorias\/(nueva|[1-9]\d*)$/, "reclutador", editorConvocatoria],
  [/^convocatorias\/([1-9]\d*)$/, "sesion", detalle],
  [/^(notificaciones|comunicados)$/, "sesion", notificaciones],
  [/^moderacion$/, "admin", bandeja],
  [/^moderacion\/([1-9]\d*)$/, "admin", revisar],
];

const roles = { egresado: "Egresado", reclutador: "Reclutador", admin: "Administración" };
let secuencia = 0;
let acciones = {};
let mensajeSiguiente = "";

function contexto(cuenta, ruta, campana) {
  return {
    destino: ubicacion(cuenta), ruta_filtros: "#/" + ruta,
    vn: { "": "core:home", "como-funciona": "core:como_funciona" }[ruta] ?? "",
    user: { is_authenticated: Boolean(cuenta) },
    request: { user: { perfil: { rol: cuenta?.rol }, get_full_name: cuenta?.nombre_visible }, GET: {} },
    ...campana,
  };
}

function pintar(vista, cuenta, ruta, campana, privada, mensaje) {
  const layout = vista.layout ?? (privada ? "dashboard" : "publico");
  raiz.dataset.layout = layout;
  const avisoRuta = mensaje ? aviso(mensaje) : "";
  const datos = { ...contexto(cuenta, ruta, campana), ...vista.datos, seccion: vista.seccion,
    html_mensaje: html(avisoRuta) };
  const contenido = (layout === "libre" ? "" : avisoRuta) + vista.pintar(datos);
  document.title = vista.titulo + (vista.titulo.startsWith("CONECTA UNSA") ? "" : " — CONECTA UNSA");
  if (layout === "dashboard") {
    raiz.innerHTML = v_dashboard_base_content({
      ...datos,
      html_dashboard_title: vista.titulo, html_user_role: vista.rol ?? roles[cuenta?.rol],
      html_sidebar_items: html(v_partials_sidebar_por_rol(datos)),
      html_sidebar_promo: "Comprometidos con tu desarrollo profesional.",
      html_topbar_actions: html(vista.topbar?.(datos) ?? ""),
      html_dashboard_content: html(contenido),
    });
  } else if (layout === "libre") {
    raiz.innerHTML = '<div id="contenido" tabindex="-1">' + contenido + "</div>";
  } else if (layout === "constancia") {
    raiz.innerHTML = v_usuarios_credencial_publica_header(datos) +
      '<main id="contenido" tabindex="-1" class="flex-1">' + contenido +
      "</main>" + v_usuarios_credencial_publica_footer(datos);
  } else {
    raiz.innerHTML = v_base_header(datos) + '<main id="contenido" tabindex="-1" class="flex-1">' +
      contenido + "</main>" + v_base_footer(datos);
  }
  requestAnimationFrame(() => window.lucide?.createIcons());
}

function avisoVistaSimple(titulo, mensaje, enlace = "") {
  return { titulo, pintar: () => '<section class="shell py-10"><h1 class="mb-4 text-2xl font-bold">' +
    texto(titulo) + "</h1>" + aviso(mensaje, true) + enlace + "</section>" };
}

function irALogin(mensaje) {
  mensajeSiguiente = mensaje;
  if (location.hash === "#/login") void renderizar();
  else location.hash = "/login";
}

async function campanaDe(cuenta) {
  if (!cuenta) return {};
  try {
    const [buzon, institucional] = await Promise.all([
      api("notificaciones/"), cuenta.rol === "egresado" ? api("notificaciones/?canal=institucionales") : null,
    ]);
    return {
      notificaciones_no_leidas: buzon.sin_leer, notificaciones_recientes: buzon.items.slice(0, 5).map(avisoVista),
      mensajes_no_leidos: institucional?.sin_leer,
    };
  } catch {
    return {};
  }
}

async function renderizar(mensaje) {
  const actual = ++secuencia;
  const [rutaBruta, parametros] = location.hash.replace(/^#\/?/, "").split("?", 2);
  const ruta = rutaBruta.replace(/\/+$/, "");
  const query = new URLSearchParams(parametros);
  const cuenta = cuentaActual();
  const textoSesion = ruta === "login" ? mensajeSiguiente : "";
  if (textoSesion) mensajeSiguiente = "";
  if (ruta === "salir") {
    try {
      await cerrarSesion();
      irALogin("Sesión cerrada.");
    } catch {
      irALogin("Sesión descartada en esta pestaña. El servidor no confirmó el cierre.");
    }
    return;
  }
  const encontrada = rutas.find(([patron]) => patron.test(ruta));
  acciones = {};
  raiz.removeAttribute("aria-busy");
  raiz.inert = false;
  if (!encontrada) {
    pintar(avisoVistaSimple("Pantalla no encontrada", "La dirección no corresponde a una pantalla.",
      '<a class="text-granate-700 underline" href="#/">Volver al inicio</a>'), cuenta, ruta, {}, false);
    return;
  }
  const [patron, rol, pagina] = encontrada;
  if (rol && (!cuenta || (rol !== "sesion" && cuenta.rol !== rol))) {
    pintar(avisoVistaSimple("Acceso requerido", "Esta pantalla requiere los permisos de su área.",
      '<a class="text-granate-700 underline" href="#/login">Iniciar sesión</a>'), cuenta, ruta, {}, false);
    return;
  }
  raiz.setAttribute("aria-busy", "true");
  raiz.inert = true;
  if (!raiz.firstElementChild) raiz.innerHTML = '<main id="contenido" class="shell py-12" tabindex="-1">' + aviso("Cargando…") + "</main>";
  try {
    const refrescar = (texto) => actual === secuencia ? renderizar(texto) : undefined;
    const [vista, campana] = await Promise.all([
      pagina({ cuenta, ruta, query, id: ruta.match(patron)[1], refrescar }),
      campanaDe(cuenta),
    ]);
    if (actual !== secuencia) return;
    acciones = { ...vista.acciones };
    if (cuenta) acciones["avisos-todos"] = async () => {
      await api("notificaciones/lectura/", { metodo: "PATCH", cuerpo: {} });
      await refrescar();
    };
    pintar(vista, cuenta, ruta, campana, Boolean(rol), (typeof mensaje === "string" ? mensaje : "") || textoSesion);
    window.scrollTo(0, 0);
  } catch (error) {
    if (actual !== secuencia) return;
    const fallo = avisoVistaSimple("Error al cargar", error.message,
      '<button type="button" data-reintentar class="rounded-lg border px-3 py-2 text-granate-700">Volver a intentar</button>');
    pintar(fallo, cuenta, ruta, {}, Boolean(rol));
  } finally {
    if (actual === secuencia) {
      raiz.removeAttribute("aria-busy");
      raiz.inert = false;
    }
  }
}

async function ejecutar(elemento, datos, boton) {
  const accion = acciones[elemento.dataset.accion];
  if (!accion || elemento.getAttribute("aria-busy") === "true") return;
  elemento.setAttribute("aria-busy", "true");
  if (boton) boton.disabled = true;
  elemento.parentElement.querySelector(":scope > [data-resultado]")?.remove();
  const salida = document.createElement("div");
  salida.setAttribute("role", "status");
  salida.setAttribute("aria-live", "polite");
  salida.dataset.resultado = "";
  elemento.after(salida);
  salida.innerHTML = aviso("Procesando…");
  for (const previo of elemento.querySelectorAll("[data-error-campo]")) previo.remove();
  for (const invalido of elemento.querySelectorAll("[aria-invalid]")) {
    invalido.removeAttribute("aria-invalid");
    if (invalido.getAttribute("aria-describedby") === invalido.id + "-error") invalido.removeAttribute("aria-describedby");
  }
  try {
    const mensaje = await accion({ datos, id: Number(elemento.dataset.id), salida });
    if (mensaje) salida.innerHTML = aviso(mensaje);
    else if (elemento.dataset.accion !== "postular") salida.remove();
  } catch (error) {
    registrarError(elemento, error, salida);
  } finally {
    elemento.removeAttribute("aria-busy");
    if (boton) boton.disabled = false;
  }
}

raiz.addEventListener("submit", (evento) => {
  evento.preventDefault();
  const form = evento.target;
  void ejecutar(form, new FormData(form, evento.submitter ?? undefined), evento.submitter);
});

raiz.addEventListener("click", (evento) => {
  const control = evento.target.closest("a[data-accion], button[data-accion], [data-reintentar]");
  if (!control) return;
  evento.preventDefault();
  if (control.hasAttribute("data-reintentar")) void renderizar();
  else void ejecutar(control, new FormData(), control instanceof HTMLButtonElement ? control : null);
});

document.querySelector("[data-salto]").addEventListener("click", (evento) => {
  evento.preventDefault();
  raiz.querySelector("#contenido, #contenido-dash")?.focus();
});

window.addEventListener("hashchange", renderizar);
window.addEventListener("sesion-caducada", () => irALogin("La sesión ha vencido. Vuelve a iniciar sesión."));
if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("./sw.js").then(async () => {
    const rutaAnterior = new URL("./app/", location.href);
    const anterior = await navigator.serviceWorker.getRegistration(rutaAnterior);
    if (anterior?.scope === rutaAnterior.href) await anterior.unregister();
  }).catch(() => undefined);
}

window.Alpine?.data("perfilDni", perfilDni);
window.Alpine?.data("formConvocatoria", formConvocatoria);
void renderizar();
