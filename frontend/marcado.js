import { backend } from "./api.js";

// Solo los controles que construye esta aplicación pueden insertarse como HTML.
class Marcado {
  constructor(contenido) { this.contenido = contenido; }
}

export function html(contenido) { return new Marcado(contenido); }
export function marca(valor) {
  const contenido = valor instanceof Marcado ? valor : valor?.marcado;
  return contenido instanceof Marcado ? contenido.contenido : texto(valor);
}

export function texto(valor) {
  return String(valor ?? "").replace(/[&<>"']/g, (caracter) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[caracter]);
}

export const truth = (v) => Array.isArray(v) ? v.length > 0 : Boolean(v);
export const predeterminado = (v, defecto) => truth(v) ? v : defecto;
export const first = (v) => v?.[0] ?? "";
export const lower = (v) => String(v ?? "").toLowerCase();
export const upper = (v) => String(v ?? "").toUpperCase();
export const length = (v) => v?.length ?? 0;
export const add = (v, otro) => Number(v) + Number(otro);
export const join = (v, separador) => Array.isArray(v) ? v.join(separador) : "";
export const pluralize = (v, terminacion = "s") => Number(v) === 1 ? "" : terminacion;
export const urlencode = (v) => encodeURIComponent(v ?? "");
export const contiene = (v, item) => Array.isArray(v) ? v.includes(item) : String(v ?? "").includes(item);

export function slice(v, limites) {
  const [inicio, fin] = limites.split(":");
  return (v ?? "").slice(inicio ? Number(inicio) : 0, fin ? Number(fin) : undefined);
}

export function repetir(valores, pintar, vacio = "") {
  if (!valores) return vacio;
  const filas = Array.isArray(valores) ? valores : Object.values(valores);
  return filas.length ? filas.map(pintar).join("") : vacio;
}

function fechaValida(entrada) {
  if (!entrada) return null;
  const convertido = new Date(entrada.length === 10 ? entrada + "T12:00:00-05:00" : entrada);
  return Number.isNaN(convertido.getTime()) ? null : convertido;
}

export function date(entrada, formato) {
  const fecha = fechaValida(entrada);
  if (!fecha) return "";
  const partes = new Intl.DateTimeFormat("es-PE", {
    day: "numeric", month: "long", year: "numeric", timeZone: "America/Lima",
  }).formatToParts(fecha);
  const valor = (k) => partes.find(({ type }) => type === k)?.value ?? "";
  const [dia, mes, anio] = ["day", "month", "year"].map(valor);
  switch (formato) {
    case "Y": return anio;
    case "j": return dia;
    case "j \\d\\e F": return dia + " de " + mes;
    case "j \\d\\e F \\d\\e Y": return dia + " de " + mes + " de " + anio;
    case "j M Y": return dia + " " + mes.slice(0, 3) + " " + anio;
    default: return new Intl.DateTimeFormat("es-PE", {
      day: "2-digit", month: "2-digit", year: "numeric", timeZone: "America/Lima",
    }).format(fecha);
  }
}

export function decimalLocal(valor) {
  return String(valor ?? "").replace(".", ",");
}

export function timesince(entrada) {
  const fecha = fechaValida(entrada);
  if (!fecha) return "";
  const minutos = Math.max(0, Math.floor((Date.now() - fecha.getTime()) / 60_000));
  if (minutos < 60) return minutos + (minutos === 1 ? " minuto" : " minutos");
  const horas = Math.floor(minutos / 60);
  if (horas < 24) return horas + (horas === 1 ? " hora" : " horas");
  const dias = Math.floor(horas / 24);
  return dias + (dias === 1 ? " día" : " días");
}

export function destinoSeguro(valor, protocolos = ["https:", "http:"]) {
  if (!valor) return "";
  try {
    const destino = new URL(valor, backend("/"));
    return protocolos.includes(destino.protocol) ? destino.href : "";
  } catch {
    return "";
  }
}

export const imagen = destinoSeguro;

const recursos = {
  "img/LOGO_UNSA.png": "logo-unsa.png",
  "img/landing-pabello.jpg": "landing-pabello.jpg",
  "img/campus.jpg": "campus.jpg",
  "img/pwa/icon-192.png": "icon-192.png",
  "img/pwa/icon-512.png": "icon-512.png",
};

export function estatico(ruta) {
  return recursos[ruta] ? "./" + recursos[ruta] : backend("/static/" + ruta);
}

const rutas = {
  "core:home": "#/", "usuarios:login": "#/login", "usuarios:logout": "#/salir",
  "core:como_funciona": "#/como-funciona", "core:privacidad": "#/privacidad", "core:terminos": "#/terminos",
  "usuarios:ayuda": "#/ayuda",
  "usuarios:dashboard": "#/feed", "usuarios:perfil": "#/perfil", "usuarios:credencial_config": "#/credencial",
  "usuarios:guardadas": "#/guardadas", "usuarios:historial": "#/historial",
  "empresas:registro": "#/registro", "empresas:dashboard": "#/empresa", "empresas:editar_perfil": "#/empresa/perfil",
  "empresas:publicar": "#/empresa/convocatorias/nueva",
  "core:panel_admin": "#/moderacion", "notificaciones:lista": "#/notificaciones",
  "notificaciones:institucionales": "#/comunicados",
  "convocatorias:detalle": "#/convocatorias/", "empresas:editar": "#/empresa/convocatorias/",
  "core:revisar_convocatoria": "#/moderacion/", "usuarios:credencial_publica": "#/credenciales-publicas/",
};

const rutasDjango = {
  admin: "/admin/", "admin:index": "/admin/",
  account_reset_password: "/accounts/password/reset/",
  google_login: "/accounts/google/login/?next=%2Ffrontend%2Fcontinuar%2F",
};

export function url(contexto, nombre, id) {
  if (nombre === "usuarios:post_login") return contexto.destino || "#/login";
  if (rutasDjango[nombre]) return backend(rutasDjango[nombre]);
  const ruta = rutas[nombre];
  if (!ruta) return "#/";
  if (id === undefined) return ruta;
  const componente = /^[\w-]+$/.test(String(id)) ? id : "";
  return ruta + componente;
}

const menus = {
  "/como-funciona/": "#/como-funciona", "/privacidad/": "#/privacidad", "/terminos/": "#/terminos",
  "/usuarios/ayuda/": "#/ayuda",
  "/usuarios/dashboard/": "#/feed", "/usuarios/perfil/": "#/perfil", "/usuarios/guardadas/": "#/guardadas",
  "/usuarios/historial/": "#/historial", "/notificaciones/": "#/notificaciones",
  "/notificaciones/institucionales/": "#/comunicados", "/empresas/dashboard/": "#/empresa",
  "/empresas/publicar/": "#/empresa/convocatorias/nueva", "/empresas/perfil/": "#/empresa/perfil",
  "/panel-admin/": "#/moderacion",
};

export function rutaMenu(ruta) {
  if (ruta?.startsWith("#/")) return ruta;
  return menus[ruta] ?? destinoSeguro(ruta);
}

export function rutaAviso(ruta) {
  if (/^\/#\/[a-z0-9/-]+$/.test(ruta)) return ruta.slice(1);
  const segura = destinoSeguro(ruta);
  if (!segura) return "";
  const url = new URL(segura);
  if (url.origin !== new URL(backend("/")).origin) return segura;
  if (menus[url.pathname]) return menus[url.pathname];
  const patrones = [
    [/^\/convocatorias\/(\d+)\/$/, "#/convocatorias/"],
    [/^\/empresas\/convocatoria\/(\d+)\/editar\/$/, "#/empresa/convocatorias/"],
    [/^\/panel-admin\/convocatoria\/(\d+)\/$/, "#/moderacion/"],
    [/^\/usuarios\/credencial\/([\w-]+)\/$/, "#/credenciales-publicas/"],
  ];
  for (const [patron, prefijo] of patrones) {
    const id = url.pathname.match(patron)?.[1];
    if (id) return prefijo + id;
  }
  return "";
}
