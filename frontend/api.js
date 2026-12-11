import { API_BASE } from "./config.js";

const base = new URL(API_BASE, window.location.href);
const sesion = { access: null, refresh: null, cuenta: null };
let renovacion = null;
let generacion = 0;

export class ErrorAPI extends Error {
  constructor(mensaje, status = 0, campos = {}) {
    super(mensaje);
    this.status = status;
    this.campos = campos;
  }
}

export function backend(ruta) {
  return new URL(ruta, base.origin).href;
}

export function cuentaActual() {
  return sesion.cuenta;
}

function registrar(tokens) {
  generacion += 1;
  Object.assign(sesion, tokens);
  return sesion.cuenta;
}

function caducar() {
  generacion += 1;
  sesion.access = null;
  sesion.refresh = null;
  sesion.cuenta = null;
}

async function enviar(url, { metodo = "GET", cuerpo, token, csrf, cookies = false } = {}) {
  const headers = { Accept: "application/json" };
  if (token) headers.Authorization = "Bearer " + token;
  if (csrf) headers["X-CSRFToken"] = csrf;
  let body;
  if (cuerpo instanceof FormData) {
    body = cuerpo;
  } else if (cuerpo !== undefined) {
    body = JSON.stringify(cuerpo);
    headers["Content-Type"] = "application/json";
  }
  let respuesta;
  try {
    respuesta = await fetch(url, {
      method: metodo, body, headers, credentials: cookies ? "include" : "omit", cache: "no-store",
    });
  } catch {
    throw new ErrorAPI("La conexión se interrumpió. Vuelve a intentarlo.");
  }
  if (respuesta.status === 204) return undefined;
  const salida = await respuesta.json().catch(() => null);
  if (!respuesta.ok) {
    throw new ErrorAPI(salida?.error?.mensaje ?? "No se pudo completar la operación.",
      respuesta.status, salida?.error?.campos);
  }
  if (!salida || !Object.hasOwn(salida, "data")) {
    throw new ErrorAPI("El servidor devolvió una respuesta inesperada.");
  }
  return salida.data;
}

function urlApi(ruta) {
  return new URL(ruta.replace(/^\/+/, ""), base);
}

async function renovar() {
  const origen = generacion;
  if (renovacion?.origen !== origen) {
    const promesa = enviar(urlApi("auth/refresh/"), { metodo: "POST", cuerpo: { refresh: sesion.refresh } })
      .then((tokens) => {
        if (origen === generacion) Object.assign(sesion, tokens);
      })
      .catch((error) => {
        if (origen === generacion && error.status === 401) {
          caducar();
          window.dispatchEvent(new Event("sesion-caducada"));
        }
        throw error;
      })
      .finally(() => {
        if (renovacion?.origen === origen) renovacion = null;
      });
    renovacion = { origen, promesa };
  }
  return renovacion.promesa;
}

export async function api(ruta, opciones = {}) {
  const requiereSesion = opciones.sesion ?? true;
  const origen = generacion;
  const accessOriginal = sesion.access;
  try {
    return await enviar(urlApi(ruta), { ...opciones, token: requiereSesion ? accessOriginal : null });
  } catch (error) {
    if (error.status !== 401 || !requiereSesion || origen !== generacion || !sesion.refresh) throw error;
    if (sesion.access === accessOriginal) await renovar();
    if (origen !== generacion || !sesion.access) throw new ErrorAPI("La sesión ha cambiado.", 401);
    return enviar(urlApi(ruta), { ...opciones, token: sesion.access });
  }
}

export async function iniciarEmpresa(username, password) {
  return registrar(await api("auth/empresa/", { metodo: "POST", cuerpo: { username, password }, sesion: false }));
}

export async function iniciarDemo(rol, password) {
  return registrar(await api("auth/demo/", { metodo: "POST", cuerpo: { rol, password }, sesion: false }));
}

async function csrfDjango() {
  const { csrf } = await enviar(backend("/frontend/seguridad/"), { cookies: true });
  return csrf;
}

export async function iniciarGoogle() {
  const csrf = await csrfDjango();
  return registrar(await enviar(urlApi("auth/institucional/"), {
    metodo: "POST", cuerpo: {}, csrf, cookies: true,
  }));
}

export async function actualizarCuenta() {
  const origen = generacion;
  const cuenta = await api("usuarios/me/");
  if (origen !== generacion) throw new ErrorAPI("La sesión ha cambiado.", 401);
  sesion.cuenta = cuenta;
  return cuenta;
}

export async function cerrarSesion() {
  const origen = generacion;
  if (renovacion?.origen === origen) await renovacion.promesa.catch(() => undefined);
  if (origen !== generacion && sesion.cuenta) return;
  const refresh = sesion.refresh;
  caducar();
  const csrf = csrfDjango().then((valor) => enviar(backend("/frontend/seguridad/"), {
    metodo: "POST", csrf: valor, cookies: true,
  }));
  if (refresh) {
    await Promise.all([
      csrf, enviar(urlApi("auth/logout/"), { metodo: "POST", cuerpo: { refresh } }),
    ]);
  } else {
    await csrf;
  }
}

export function multipart(partes, archivos) {
  const carga = new FormData();
  for (const [clave, valor] of Object.entries(partes)) carga.append(clave, JSON.stringify(valor));
  for (const [clave, archivo] of Object.entries(archivos)) carga.append(clave, archivo);
  return carga;
}
