import { backend } from "./api.js";
import { destinoSeguro, html, texto } from "./marcado.js";

export const TIPOS = [
  ["practica_preprofesional", "Práctica preprofesional"], ["practica_profesional", "Práctica profesional"],
  ["trainee", "Trainee / Jóvenes Profesionales"], ["empleo", "Empleo / Convocatoria laboral"],
  ["cas", "Empleo público / CAS"], ["voluntariado", "Voluntariado"],
  ["beca", "Beca / Formación"], ["consultoria", "Consultoría / Locación de servicios"],
];
export const ESTADOS = [["estudiante", "Estudiante"], ["egresado", "Egresado"], ["titulado", "Titulado"]];
export const MODALIDADES = [["presencial", "Presencial"], ["remoto", "Remoto"], ["hibrido", "Híbrido"]];
export const estadosConv = [
  ["borrador", "Borrador"], ["pendiente", "Pendiente"], ["observada", "Observada"], ["publicada", "Publicada"],
  ["rechazada", "Rechazada"], ["caducada", "Caducada"],
];
export const FRECUENCIAS = [["diaria", "Diaria"], ["semanal", "Semanal"], ["quincenal", "Quincenal"], ["ninguna", "Ninguna"]];
export const CREDENCIALES = [
  ["idioma", "Idioma"], ["taller", "Taller o curso"], ["beca", "Beca"], ["olimpiada", "Olimpiada"],
  ["voluntariado", "Voluntariado"], ["intercambio", "Intercambio"], ["representacion", "Representación"],
  ["evento", "Evento"], ["incubadora_jaku", "Incubadora Jaku"], ["practica_convalidada", "Práctica convalidada"],
  ["articulo", "Artículo"], ["tesis", "Tesis"],
];

export function etiqueta(opciones, clave) {
  return opciones.find(([valor]) => valor === clave)?.[1] ?? clave ?? "";
}

export function campo(nombre, label, opciones = {}) {
  const { tipo = "text", valor = "", items, atributos = {}, ayuda = "", name = nombre, requerido, deshabilitado } = opciones;
  const id = "id_" + name.replaceAll(".", "_");
  const extras = Object.entries(atributos).map(([k, v]) => " " + k + '="' + texto(v) + '"').join("");
  const base = ' id="' + texto(id) + '" name="' + texto(name) + '"' + extras +
    (requerido ? " required" : "") + (deshabilitado ? " disabled" : "");
  let contenido;
  if (items) {
    const opciones = items.map(([v, titulo]) => '<option value="' + texto(v) + '"' +
      (String(v) === String(valor ?? "") ? " selected" : "") + ">" + texto(titulo) + "</option>");
    contenido = "<select" + base + ">" + opciones.join("") + "</select>";
  } else if (tipo === "textarea") {
    contenido = "<textarea" + base + ">" + texto(valor) + "</textarea>";
  } else {
    const dato = tipo === "checkbox" ? (valor ? " checked" : "") : tipo === "file" ? "" : ' value="' + texto(valor) + '"';
    contenido = '<input type="' + texto(tipo) + '"' + base + dato + ">";
  }
  return {
    name: nombre, label, id_for_label: id, html_name: name, help_text: ayuda, value: valor,
    label_tag: html('<label for="' + texto(id) + '">' + texto(label) + "</label>"),
    ...(items ? { field: { choices: items } } : {}),
    marcado: html(contenido),
  };
}

export function casillas(nombre, opciones, valores = []) {
  return opciones.map(([id, label]) => ({
    choice_label: label,
    control: html('<input type="checkbox" class="h-4 w-4 accent-granate-700" name="' + texto(nombre) +
      '" value="' + texto(id) + '"' + (valores.includes(id) ? " checked" : "") + ">"),
  }));
}

export function campos(definiciones, inicial = {}, prefijo = "") {
  return definiciones.map(([nombre, label, opciones]) =>
    campo(nombre, label, {
      ...opciones, valor: inicial[nombre], name: prefijo ? prefijo + "." + nombre : nombre,
    }));
}

export function empresaVista(e = {}) {
  const nombre = e.nombre ?? (e.nombre_comercial || e.razon_social);
  return {
    ...e, nombre, nombre_comercial: e.nombre_comercial || e.nombre, logo_src: destinoSeguro(e.logo_src),
    banner_src: destinoSeguro(e.banner_src),
    get_estado_display: etiqueta([["pendiente", "Pendiente de activación"], ["activa", "Activa"], ["rechazada", "Rechazada"]], e.estado),
    toString: () => nombre ?? "",
  };
}

const hoyEnLima = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Lima" });
function diasParaCierre(fecha) {
  return Math.round((Date.parse(fecha) - Date.parse(hoyEnLima.format(new Date()))) / 86400000);
}

export function convocatoriaVista(c, e) {
  const dias = c.fecha_limite ? diasParaCierre(c.fecha_limite) : null;
  return {
    ...c, empresa: empresaVista(e?.id === c.empresa.id ? { ...e, ...c.empresa } : c.empresa),
    get_tipo_display: etiqueta(TIPOS, c.tipo), get_modalidad_display: etiqueta(MODALIDADES, c.modalidad),
    get_estado_display: etiqueta(estadosConv, c.estado),
    dias_para_cierre: dias, dias_restantes: dias,
    cierra_pronto: dias !== null && dias >= 0 && dias <= 3,
  };
}

export function aviso(mensaje, error = false) {
  return '<p role="' + (error ? "alert" : "status") + '" class="mb-4 rounded-lg border px-4 py-2.5 text-sm ' +
    (error ? "border-peligro/30 bg-peligro/5 text-peligro" : "border-granate-100 bg-granate-50 text-granate-700") +
    '">' + texto(mensaje) + "</p>";
}

export function registrarError(form, error, salida) {
  salida.innerHTML = aviso(error.message, true);
  for (const [nombre, mensajes] of Object.entries(error.campos ?? {})) {
    const entrada = form.elements?.namedItem(nombre);
    if (!(entrada instanceof HTMLElement)) continue;
    entrada.setAttribute("aria-invalid", "true");
    const detalle = document.createElement("p");
    detalle.className = "mt-1 text-xs text-peligro";
    detalle.dataset.errorCampo = "";
    detalle.id = entrada.id ? entrada.id + "-error" : "";
    detalle.textContent = Array.isArray(mensajes) ? mensajes.join(" ") : String(mensajes);
    if (detalle.id) entrada.setAttribute("aria-describedby", detalle.id);
    entrada.after(detalle);
  }
}

export function mapaCampos(lista) {
  return Object.fromEntries(lista.map((f) => [f.name, f]));
}
