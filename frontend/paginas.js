import { api, backend, iniciarEmpresa, iniciarGoogle, actualizarCuenta } from "./api.js";
import { aviso, bloque, el, enlace, formulario, metricas, tarjetaConvocatoria, textoEstado } from "./ui.js";

export const TIPOS = [
  ["practica_preprofesional", "Práctica preprofesional"], ["practica_profesional", "Práctica profesional"],
  ["trainee", "Trainee"], ["empleo", "Empleo"], ["cas", "CAS"], ["voluntariado", "Voluntariado"],
  ["beca", "Beca"], ["consultoria", "Consultoría"],
];
const ESTADOS = [["estudiante", "Estudiante"], ["egresado", "Egresado"], ["titulado", "Titulado"]];
const FRECUENCIAS = [["diaria", "Diaria"], ["semanal", "Semanal"], ["quincenal", "Quincenal"], ["ninguna", "Ninguna"]];
const CREDENCIALES = [
  ["idioma", "Idioma"], ["taller", "Taller o curso"], ["beca", "Beca"], ["olimpiada", "Olimpiada"],
  ["voluntariado", "Voluntariado"], ["intercambio", "Intercambio"], ["representacion", "Representación"],
  ["evento", "Evento"], ["incubadora_jaku", "Incubadora Jaku"], ["practica_convalidada", "Práctica convalidada"],
  ["articulo", "Artículo"], ["tesis", "Tesis"],
];

export const encabezado = (titulo, subtitulo) => bloque("header", "titulo",
  el("h1", {}, titulo), subtitulo ? el("p", { class: "introduccion" }, subtitulo) : null);

export function catalogo() {
  return api("taxonomia/").then((d) => d.carreras.map((c) => [c.id, c.nombre]));
}

export function ubicacion(cuenta) {
  return {
    "completar-perfil": "#/perfil", "dashboard-egresado": "#/feed",
    "dashboard-empresa": "#/empresa", "panel-admin": "#/moderacion",
  }[cuenta.destino] ?? "#/";
}

export function accion(texto, ejecutar, salida, { secundario = true, test } = {}) {
  const boton = el("button", { type: "button", class: secundario ? "boton secundario" : "boton",
    "data-testid": test }, texto);
  boton.addEventListener("click", async () => {
    boton.disabled = true;
    try {
      const mensaje = await ejecutar();
      if (mensaje) salida.replaceChildren(aviso(mensaje));
    } catch (error) {
      salida.replaceChildren(aviso(error.message, true));
    } finally {
      boton.disabled = false;
    }
  });
  return boton;
}

export async function inicio() {
  const data = await api("inicio/", { sesion: false });
  const hero = bloque("section", "hero", bloque("div", "ancho",
    bloque("div", "columna", el("p", { class: "etiqueta" }, "Servicio oficial de la UNSA"),
      el("h1", {}, "Encuentra tu ", el("em", {}, "oportunidad ideal")),
      el("p", {}, "Consulta convocatorias verificadas por la UNSA y descubre oportunidades para tu carrera."),
      bloque("div", "acciones", enlace("Ver convocatorias", "#/feed", "boton"),
        enlace("Cómo funciona", backend("/como-funciona/"), "boton secundario")),
      bloque("div", "contadores",
        el("span", {}, data.metricas.convocatorias_activas + " convocatorias activas"),
        el("span", {}, data.metricas.empresas_participantes + " empresas participantes"),
        el("span", {}, data.metricas.carreras_cubiertas + " carreras cubiertas"),
        el("span", {}, data.metricas.indice_transparencia + "% de transparencia")))));
  const contenido = bloque("section", "ancho seccion",
    bloque("div", "puertas",
      bloque("article", "tarjeta", el("h3", {}, "Egresados y estudiantes"), el("p", {}, "Completa tu perfil y filtra las oportunidades."),
        enlace("Ingresar como talento", "#/login", "boton")),
      bloque("article", "tarjeta", el("h3", {}, "Empresas"), el("p", {}, "Registra tu empresa y publica convocatorias."),
        enlace("Registrar empresa", "#/registro", "boton secundario"))),
    el("h2", {}, "Categorías profesionales"),
    bloque("div", "mosaico", data.categorias.map((c) => bloque("article", "tarjeta", el("h3", {}, c.label),
      el("p", {}, c.conteo + " convocatorias")))),
    el("h2", {}, "Convocatorias destacadas"),
    data.destacadas.length ? bloque("div", "mosaico", data.destacadas.map((c) => tarjetaConvocatoria(c))) : aviso("Todavía no hay convocatorias vigentes."),
    el("h2", {}, "Actividad de la semana"),
    metricas(data.resumen, { nuevas: "Convocatorias nuevas", empresas: "Empresas", areas: "Áreas", vistas: "Vistas" }));
  return [hero, contenido];
}

export function login() {
  const google = backend("/accounts/google/login/?next=" + encodeURIComponent("/frontend/continuar/"));
  return bloque("section", "ancho seccion", encabezado("Iniciar sesión", "Elige la entrada que corresponde a tu cuenta."),
    bloque("div", "puertas",
      bloque("article", "tarjeta", el("h2", {}, "Soy de la UNSA"), el("p", {}, "Accede con tu cuenta Google Workspace institucional."),
        enlace("Continuar con Google", google, "boton"),
        el("p", {}, enlace("Tengo una sesión institucional iniciada", "#/google"))),
      bloque("article", "tarjeta", el("h2", {}, "Soy empresa"),
        formulario([
          { nombre: "username", etiqueta: "Usuario", requerido: true, autocomplete: "username" },
          { nombre: "password", etiqueta: "Contraseña", tipo: "password", requerido: true, autocomplete: "current-password" },
        ], async (valores) => {
          window.location.hash = ubicacion(await iniciarEmpresa(valores.username, valores.password));
        }, { boton: "Ingresar como empresa" }),
        enlace("Recuperar contraseña", backend("/accounts/password/reset/")), " · ",
        enlace("Registrar una empresa", "#/registro"))));
}

export async function google() {
  try {
    window.location.hash = ubicacion(await iniciarGoogle());
    return aviso("Sesión institucional iniciada.");
  } catch (error) {
    return bloque("section", "ancho seccion", encabezado("Acceso institucional"),
      aviso(error.message, true), enlace("Volver al inicio de sesión", "#/login", "boton"));
  }
}

export async function perfil({ cuenta, refrescar }) {
  const [actual, carreras] = await Promise.all([api("usuarios/me/perfil/"), catalogo()]);
  const estado = actual.estado_academico;
  const carrera = actual.carrera_id;
  if (!cuenta.perfil_completo) {
    const identidad = el("div", {});
    return bloque("section", "seccion", encabezado("Completar perfil", "Registra los datos académicos y tus consentimientos."),
      el("h2", {}, "Validar DNI"),
      formulario([{ nombre: "dni", etiqueta: "DNI", maxlength: 8, requerido: true }],
        async ({ dni }) => {
          const datos = await api("integraciones/validar-dni/?dni=" + encodeURIComponent(dni));
          identidad.replaceChildren(aviso(
            datos.estado === "validado" ? datos.nombres + " · " + datos.carrera + " · " + datos.estado_academico
              : "El padrón no encontró coincidencias. Puedes declarar tu carrera y estado académico.",
          ));
          const entrada = document.getElementById("campo-dni_alta");
          if (entrada) entrada.value = dni;
        }, { boton: "Validar DNI" }), identidad,
      el("h2", {}, "Datos y consentimiento"),
      formulario([
        { nombre: "dni_alta", etiqueta: "DNI validado (opcional)", maxlength: 8, omitirVacio: true },
        { nombre: "carrera_id", etiqueta: "Carrera", tipo: "select", entero: true, items: carreras, omitirVacio: true },
        { nombre: "estado_academico", etiqueta: "Estado académico", tipo: "select", items: ESTADOS, omitirVacio: true },
        { nombre: "consentimiento_datos", etiqueta: "Autorizo el tratamiento de mis datos", tipo: "checkbox", requerido: true },
        { nombre: "consentimiento_matching", etiqueta: "Autorizo el matching de mi perfil", tipo: "checkbox", requerido: true },
        { nombre: "consentimiento_credencial_publica", etiqueta: "Activar mi credencial pública", tipo: "checkbox" },
      ], async ({ dni_alta, ...valores }) => {
        await api("usuarios/me/perfil/", { metodo: "PUT", cuerpo: { ...valores, ...(dni_alta ? { dni: dni_alta } : {}) } });
        await actualizarCuenta();
        await refrescar();
      }, { inicial: { carrera_id: carrera, estado_academico: estado }, boton: "Completar perfil" }));
  }
  const salida = el("div", {});
  return bloque("section", "seccion", encabezado("Mi perfil", "Gestiona tu información académica, tus intereses y credenciales."),
    metricas({ pct: actual.completitud.pct + "%", credenciales: actual.credenciales.length },
      { pct: "Completitud del perfil", credenciales: "Credenciales" }),
    el("h2", {}, "Preferencias"),
    actual.identidad_verificada ? aviso("La carrera y el estado académico están verificados por el padrón.") : null,
    formulario([
      { nombre: "carrera_id", etiqueta: "Carrera principal", tipo: "select", entero: true, items: carreras, soloLectura: actual.identidad_verificada },
      { nombre: "estado_academico", etiqueta: "Estado académico", tipo: "select", items: ESTADOS, soloLectura: actual.identidad_verificada },
      { nombre: "carreras_extra", etiqueta: "Carreras adicionales", tipo: "multiple", entero: true, items: carreras },
      { nombre: "frecuencia", etiqueta: "Frecuencia de notificaciones", tipo: "select", items: FRECUENCIAS, requerido: true },
      { nombre: "tipos_preferidos", etiqueta: "Tipos preferidos", tipo: "multiple", items: TIPOS },
      { nombre: "categorias_silenciadas", etiqueta: "Categorías silenciadas", tipo: "multiple", items: TIPOS },
    ], async (valores) => {
      await api("usuarios/me/preferencias/", { metodo: "PATCH", cuerpo: valores });
      return "Preferencias guardadas.";
    }, { inicial: actual, boton: "Guardar preferencias" }),
    el("h2", {}, "Credenciales"),
    bloque("div", "lista", actual.credenciales.map((c) => bloque("article", "tarjeta fila",
      el("div", {}, el("strong", {}, c.detalle || textoEstado(c.tipo)), el("p", {}, textoEstado(c.fuente))),
      c.fuente === "autodeclarado" ? accion("Eliminar", async () => {
        await api("usuarios/me/credenciales/" + c.id + "/", { metodo: "DELETE" });
        await refrescar();
      }, salida) : null))),
    salida,
    formulario([
      { nombre: "tipo", etiqueta: "Tipo de credencial", tipo: "select", items: CREDENCIALES, requerido: true },
      { nombre: "detalle", etiqueta: "Detalle", maxlength: 255 },
      { nombre: "visible_para_empresas", etiqueta: "Visible para empresas", tipo: "checkbox" },
    ], async (valores) => {
      await api("usuarios/me/credenciales/", { metodo: "POST", cuerpo: valores });
      await refrescar();
    }, { boton: "Agregar credencial" }),
    el("h2", {}, "Credencial pública"),
    actual.credencial_publica.activa && actual.credencial_publica.slug ?
      enlace("Abrir mi credencial", "#/credenciales-publicas/" + actual.credencial_publica.slug) : null,
    formulario([{ nombre: "activa", etiqueta: "Publicar mi credencial", tipo: "checkbox" }], async (valores) => {
      await api("usuarios/me/credencial-publica/", { metodo: "PUT", cuerpo: valores });
      await refrescar();
    }, { inicial: actual.credencial_publica, boton: "Guardar visibilidad" }));
}

export async function credencialPublica({ id }) {
  const ficha = await api("usuarios/credenciales-publicas/" + encodeURIComponent(id) + "/", { sesion: false });
  return bloque("section", "ancho seccion", encabezado(ficha.nombre, "Credencial pública"),
    el("p", {}, [ficha.carrera, ficha.estado_academico].filter(Boolean).join(" · ")),
    bloque("div", "lista", ficha.credenciales.map((c) =>
      bloque("article", "tarjeta", el("h3", {}, c.detalle || c.tipo), el("p", {}, textoEstado(c.fuente))))));
}
