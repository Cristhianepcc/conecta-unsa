import { api, backend, multipart } from "./api.js";
import { catalogo, encabezado, TIPOS } from "./paginas.js";
import { aviso, bloque, el, enlace, formulario, metricas, segura, tarjetaConvocatoria, textoEstado } from "./ui.js";

const TIPOS_EMPRESA = [
  ["sac", "S.A.C."], ["sa", "S.A."], ["srl", "S.R.L."], ["eirl", "E.I.R.L."],
  ["ong", "ONG o asociación"], ["publica", "Entidad pública"], ["otra", "Otra"],
];
const EMPRESA = [
  { nombre: "razon_social", etiqueta: "Razón social", requerido: true },
  { nombre: "nombre_comercial", etiqueta: "Nombre comercial" },
  { nombre: "tipo", etiqueta: "Tipo de empresa", tipo: "select", items: TIPOS_EMPRESA },
  { nombre: "ciiu", etiqueta: "CIIU" },
  { nombre: "telefono", etiqueta: "Teléfono", tipo: "tel" },
  { nombre: "direccion", etiqueta: "Dirección" },
  { nombre: "web", etiqueta: "Sitio web", tipo: "url" },
  { nombre: "linkedin", etiqueta: "LinkedIn", tipo: "url" },
  { nombre: "video_url", etiqueta: "Video", tipo: "url" },
  { nombre: "descripcion", etiqueta: "Descripción de la empresa", tipo: "textarea" },
];
const IMAGENES = [
  { nombre: "logo_img", etiqueta: "Logo de la empresa", tipo: "file", accept: "image/*" },
  { nombre: "banner_img", etiqueta: "Banner de la empresa", tipo: "file", accept: "image/*" },
];
const RECLUTADOR = [
  { nombre: "username", etiqueta: "Usuario del reclutador", requerido: true, autocomplete: "username" },
  { nombre: "password1", etiqueta: "Contraseña", tipo: "password", requerido: true, autocomplete: "new-password" },
  { nombre: "password2", etiqueta: "Confirma la contraseña", tipo: "password", requerido: true, autocomplete: "new-password" },
  { nombre: "nombres", etiqueta: "Nombres", requerido: true },
  { nombre: "ap_paterno", etiqueta: "Apellido paterno", requerido: true },
  { nombre: "ap_materno", etiqueta: "Apellido materno" },
  { nombre: "dni", etiqueta: "DNI del reclutador", maxlength: 8 },
  { nombre: "cargo", etiqueta: "Cargo" },
  { nombre: "email", etiqueta: "Correo del reclutador", tipo: "email" },
  { nombre: "telefono", etiqueta: "Teléfono del reclutador", tipo: "tel" },
];

export function registroEmpresa() {
  const salida = bloque("section", "ancho seccion", encabezado("Registrar empresa",
    "Completa los datos de la empresa y la cuenta de su reclutador. La publicación se habilita tras la verificación."));
  const empresa = [
    { nombre: "ruc", etiqueta: "RUC", requerido: true, maxlength: 11, ayuda: "11 dígitos" }, ...EMPRESA,
  ].map((c) => ({ ...c, nombre: "empresa." + c.nombre }));
  const reclutador = RECLUTADOR.map((c) => ({ ...c, nombre: "reclutador." + c.nombre }));
  salida.append(formulario([...empresa, ...IMAGENES, ...reclutador], async (valores, archivos) => {
    const partes = { empresa: {}, reclutador: {} };
    for (const [campo, valor] of Object.entries(valores)) {
      const [grupo, nombre] = campo.split(".");
      partes[grupo][nombre] = valor;
    }
    const cuerpo = Object.keys(archivos).length ? multipart(partes, archivos) : partes;
    const ficha = await api("empresas/", { metodo: "POST", cuerpo, sesion: false });
    salida.replaceChildren(encabezado("Empresa registrada"),
      aviso(ficha.razon_social + " se encuentra pendiente de verificación."),
      enlace("Iniciar sesión", "#/login", "boton"));
  }, { boton: "Registrar empresa" }));
  return salida;
}

function imagen(valor, alt) {
  if (!valor) return null;
  const url = segura(backend(valor));
  return url ? el("img", { src: url, alt, class: "vista-imagen", loading: "lazy" }) : null;
}

export async function perfilEmpresa({ refrescar }) {
  const ficha = await api("empresas/me/");
  return bloque("section", "seccion", encabezado("Perfil de empresa", ficha.razon_social),
    bloque("div", "acciones", imagen(ficha.logo_src, "Logo actual"), imagen(ficha.banner_src, "Banner actual")),
    el("p", {}, "RUC " + ficha.ruc + " · " + textoEstado(ficha.estado)),
    formulario([
      ...EMPRESA, ...IMAGENES,
      { nombre: "quitar_logo", etiqueta: "Quitar logo actual", tipo: "checkbox" },
      { nombre: "quitar_banner", etiqueta: "Quitar banner actual", tipo: "checkbox" },
    ], async ({ quitar_logo, quitar_banner, ...valores }, archivos) => {
      if (quitar_logo && !archivos.logo_img) valores.logo_img = null;
      if (quitar_banner && !archivos.banner_img) valores.banner_img = null;
      const cuerpo = Object.keys(archivos).length ? multipart({ empresa: valores }, archivos) : valores;
      await api("empresas/me/", { metodo: "PATCH", cuerpo });
      await refrescar();
    }, { inicial: ficha, boton: "Actualizar perfil de empresa" }));
}

export async function dashboardEmpresa() {
  const panel = await api("empresas/me/dashboard/");
  const ficha = panel.empresa;
  const listado = bloque("div", "mosaico");
  function mostrar(estado) {
    const filtradas = panel.convocatorias.filter((conv) => estado === "todas" || conv.estado === estado);
    listado.replaceChildren(...(filtradas.length ? filtradas.map((conv) =>
      tarjetaConvocatoria(conv, [enlace("Editar", "#/empresa/convocatorias/" + conv.id, "boton secundario")]))
      : [aviso("No hay convocatorias para este estado.")]));
  }
  mostrar("todas");
  const filtros = bloque("div", "filtros");
  for (const [estado, n] of Object.entries(panel.conteos)) {
    filtros.append(el("button", { type: "button", class: "boton secundario", onclick: () => mostrar(estado) },
      textoEstado(estado) + " (" + n + ")"));
  }
  const panelActivo = panel.metricas ? [
    enlace("Publicar convocatoria", "#/empresa/convocatorias/nueva", "boton"),
    el("h2", {}, "Indicadores"),
    metricas({ ...panel.metricas, vistas: panel.metricas.vistas.total, guardadas: panel.metricas.guardadas.total },
      { activas: "Activas", publicadas: "Publicadas", alcance: "Alcance", vistas: "Vistas", guardadas: "Guardadas" }),
    panel.atencion ? el("p", {}, panel.atencion.observadas + " observadas · " + panel.atencion.por_vencer + " por vencer") : null,
    panel.transparencia_resumen ? bloque("article", "tarjeta", el("h3", {}, "Transparencia del panel"),
      el("p", {}, panel.transparencia_resumen.promedio + "% de promedio"),
      el("ul", {}, panel.transparencia_resumen.criterios.map((c) =>
        el("li", {}, c.etiqueta + ": " + c.cumplen + " de " + c.total + " cumplen")))) : null,
    el("h2", {}, "Mis convocatorias"), filtros, listado,
  ] : aviso("La empresa tiene estado " + textoEstado(ficha.estado) + ". La publicación se habilita al activarse la cuenta.");
  return bloque("section", "seccion", encabezado("Panel de empresa", ficha.razon_social),
    bloque("div", "acciones", enlace("Editar perfil de empresa", "#/empresa/perfil", "boton secundario")),
    el("p", {}, "Completitud del perfil: " + panel.completitud.pct + "%"), panelActivo);
}

const BASICOS = [
  { nombre: "tipo", etiqueta: "Tipo de convocatoria", tipo: "select", items: TIPOS },
  { nombre: "titulo", etiqueta: "Título de la convocatoria", maxlength: 255 },
  { nombre: "descripcion", etiqueta: "Descripción y requisitos", tipo: "textarea" },
  { nombre: "modalidad", etiqueta: "Modalidad", tipo: "select",
    items: [["presencial", "Presencial"], ["remoto", "Remoto"], ["hibrido", "Híbrido"]] },
  { nombre: "ubicacion", etiqueta: "Ubicación" },
  { nombre: "duracion_estimada", etiqueta: "Duración estimada" },
  { nombre: "fecha_limite", etiqueta: "Fecha límite", tipo: "date" },
  { nombre: "medio_postulacion", etiqueta: "Medio de postulación" },
  { nombre: "email_contacto", etiqueta: "Correo de contacto", tipo: "email" },
  { nombre: "no_discriminacion", etiqueta: "Declaro que la convocatoria no discrimina", tipo: "checkbox" },
];
const DETALLES = [
  { nombre: "regimen", etiqueta: "Régimen laboral" },
  { nombre: "subvencion_remuneracion", etiqueta: "Subvención o remuneración (S/)", tipo: "number", min: 0, step: "0.01", omitirVacio: true },
  { nombre: "jornada_horas", etiqueta: "Horas semanales", tipo: "number", min: 0, entero: true, omitirVacio: true },
  { nombre: "requiere_convenio", etiqueta: "Requiere convenio UNSA", tipo: "checkbox" },
  { nombre: "ciclo_minimo", etiqueta: "Ciclo mínimo", tipo: "number", min: 0, entero: true, omitirVacio: true },
  { nombre: "tiempo_egreso_meses", etiqueta: "Tiempo desde egreso (meses)", tipo: "number", min: 0, entero: true, omitirVacio: true },
  { nombre: "bases_url", etiqueta: "Enlace a bases", tipo: "url" },
  { nombre: "cronograma", etiqueta: "Cronograma", tipo: "textarea" },
  { nombre: "entidad_otorgante", etiqueta: "Entidad otorgante" },
  { nombre: "no_vinculo", etiqueta: "No genera vínculo laboral", tipo: "checkbox" },
  { nombre: "incluye_seguro", etiqueta: "Incluye seguro", tipo: "checkbox" },
  { nombre: "banda_salarial_min", etiqueta: "Banda salarial mínima (S/)", tipo: "number", min: 0, step: "0.01", omitirVacio: true },
  { nombre: "banda_salarial_max", etiqueta: "Banda salarial máxima (S/)", tipo: "number", min: 0, step: "0.01", omitirVacio: true },
  { nombre: "salario_confidencial", etiqueta: "Salario confidencial", tipo: "checkbox" },
  { nombre: "vacantes", etiqueta: "Vacantes", tipo: "number", min: 0, entero: true, omitirVacio: true },
  { nombre: "beneficios", etiqueta: "Beneficios", tipo: "textarea" },
  { nombre: "discapacidad", etiqueta: "Abierta a personas con discapacidad", tipo: "checkbox" },
];

export async function editorConvocatoria({ id }) {
  const editando = id !== "nueva";
  const ruta = "convocatorias/" + (editando ? id + "/" : "");
  const [carreras, convocatoria] = await Promise.all([catalogo(), editando ? api(ruta) : {}]);
  const basicos = BASICOS.map((campo) => ({
    ...campo,
    requerido: !editando,
    omitirVacio: editando && ["medio_postulacion", "email_contacto", "fecha_limite"].includes(campo.nombre),
    ayuda: editando && ["medio_postulacion", "email_contacto"].includes(campo.nombre) ?
      "Completa el campo si deseas sustituir su valor actual." : undefined,
  }));
  const observada = convocatoria.estado === "observada";
  const titulo = editando ? (observada ? "Corregir convocatoria" : "Editar convocatoria") : "Publicar convocatoria";
  const seccion = bloque("section", "seccion", encabezado(titulo,
    "Completa los datos y revisa los requisitos del tipo de oportunidad."),
    observada ? bloque("div", "aviso", "Consulta la observación del equipo en ",
      enlace("Notificaciones", "#/notificaciones"), " antes de reenviar esta convocatoria.") : null,
    enlace("Volver al panel", "#/empresa", "boton secundario"));
  seccion.append(formulario([...basicos, ...DETALLES, {
    nombre: "carreras_objetivo", etiqueta: "Carreras objetivo", tipo: "multiple", entero: true, items: carreras,
  }], async (valores) => {
    const resultado = await api(ruta, { metodo: editando ? "PATCH" : "POST", cuerpo: valores });
    seccion.replaceChildren(encabezado(editando ? "Convocatoria actualizada" : "Convocatoria enviada"),
      aviso(resultado.titulo + " · " + textoEstado(resultado.estado)), enlace("Volver al panel", "#/empresa", "boton"));
  }, { inicial: convocatoria, boton: editando ? "Actualizar y reenviar" : "Enviar convocatoria" }));
  return seccion;
}
