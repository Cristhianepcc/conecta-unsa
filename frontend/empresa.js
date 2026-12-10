import { api, multipart } from "./api.js";
import { v_empresas_registro_content, v_empresas_registro_exito_content } from "./publico-vista.js";
import {
  v_empresas_dashboard_dashboard_content, v_empresas_editar_perfil_dashboard_content,
  v_empresas_publicar_dashboard_content, v_empresas_editar_dashboard_content, v_empresas_dashboard_topbar_actions,
} from "./empresa-vista.js";
import { catalogo } from "./paginas.js";
import { campos, casillas, convocatoriaVista, empresaVista, mapaCampos, MODALIDADES, TIPOS } from "./ui.js";

const clasesEmpresa = [["", "---------"], ["sac", "S.A.C."], ["sa", "S.A."], ["srl", "S.R.L."], ["eirl", "E.I.R.L."],
  ["ong", "ONG / Asociación"], ["publica", "Entidad pública"], ["otra", "Otra"]];
const imagenes = [
  ["logo_img", "Logo (archivo)", { tipo: "file", atributos: { accept: "image/*" } }],
  ["banner_img", "Banner (archivo)", { tipo: "file", atributos: { accept: "image/*" } }],
];
const camposEmpresa = [
  ["razon_social", "Razón social", { requerido: true, atributos: { maxlength: 255 } }],
  ["nombre_comercial", "Nombre comercial"], ["tipo", "Tipo", { items: clasesEmpresa }],
  ["ciiu", "CIIU"], ["telefono", "Teléfono"], ["direccion", "Dirección"],
  ["web", "Sitio web", { tipo: "url" }], ["linkedin", "LinkedIn", { tipo: "url" }],
  ...imagenes, ["video_url", "Video", { tipo: "url" }], ["descripcion", "Descripción", { tipo: "textarea", atributos: { rows: 5 } }],
];
const reclutador = [
  ["dni", "DNI", { atributos: { maxlength: 8 } }], ["nombres", "Nombres", { requerido: true }],
  ["ap_paterno", "Apellido paterno", { requerido: true }], ["ap_materno", "Apellido materno"],
  ["cargo", "Cargo"], ["email", "Correo", { tipo: "email" }], ["telefono", "Teléfono"],
  ["username", "Usuario", { requerido: true, atributos: { autocomplete: "username" } }],
  ["password1", "Contraseña", { requerido: true, tipo: "password", atributos: { minlength: 8, autocomplete: "new-password" } }],
  ["password2", "Repite la contraseña", { requerido: true, tipo: "password", atributos: { autocomplete: "new-password" } }],
];

function datosEmpresa(datos, registro = false) {
  const cuerpo = {};
  const archivos = {};
  for (const [clave, valor] of datos) {
    const [grupo, nombre] = registro && clave.includes(".") ? clave.split(".") : ["empresa", clave];
    if (valor instanceof File) {
      if (valor.size) archivos[nombre] = valor;
    } else if (!nombre.startsWith("quitar_")) {
      if (registro) (cuerpo[grupo] ??= {})[nombre] = valor;
      else cuerpo[nombre] = valor;
    }
  }
  for (const [k, nombre] of [["quitar_logo", "logo_img"], ["quitar_banner", "banner_img"]]) {
    if (!registro && datos.has(k) && !archivos[nombre]) cuerpo[nombre] = null;
  }
  const partes = registro ? cuerpo : { empresa: cuerpo };
  return Object.keys(archivos).length ? multipart(partes, archivos) : cuerpo;
}

export function registroEmpresa() {
  return {
    titulo: "Registro de empresa", layout: "publico", pintar: v_empresas_registro_content,
    datos: {
      empresa_form: campos([["ruc", "RUC", { requerido: true, atributos: { maxlength: 11, inputmode: "numeric" } }],
        ...camposEmpresa], {}, "empresa"),
      reclutador_form: campos(reclutador, {}, "reclutador"),
    },
    acciones: { async "registro-empresa"({ datos }) {
      await api("empresas/", { metodo: "POST", cuerpo: datosEmpresa(datos, true), sesion: false });
      location.hash = "/registro/exito";
    } },
  };
}

export function registroExito() {
  return { titulo: "Registro enviado", layout: "publico", pintar: v_empresas_registro_exito_content };
}

export async function dashboardEmpresa() {
  const panel = await api("empresas/me/dashboard/");
  const empresa = empresaVista(panel.empresa);
  const { atencion, conteos } = panel;
  return {
    titulo: "Mis convocatorias", rol: empresa.razon_social, seccion: "dashboard",
    pintar: v_empresas_dashboard_dashboard_content, topbar: v_empresas_dashboard_topbar_actions,
    datos: {
      ...panel, empresa, puede_publicar: empresa.puede_publicar,
      conteos: Object.fromEntries(["todas", "publicada", "pendiente", "observada", "borrador"].map((k) =>
        [k, conteos[k] ?? 0])),
      convocatorias: panel.convocatorias.map((c) => convocatoriaVista(c, empresa)),
      atencion: atencion && { ...atencion, obs_unica: atencion.obs_unica_id ? { id: atencion.obs_unica_id } : null },
    },
  };
}

export async function perfilEmpresa({ refrescar }) {
  const [ficha, panel] = await Promise.all([api("empresas/me/"), api("empresas/me/dashboard/")]);
  const empresa = empresaVista(ficha);
  return {
    titulo: "Perfil de empresa", seccion: "perfil", rol: empresa.razon_social,
    pintar: v_empresas_editar_perfil_dashboard_content,
    datos: { empresa, puede_publicar: empresa.puede_publicar, completitud: panel.completitud,
      form: mapaCampos(campos(camposEmpresa, empresa)) },
    acciones: { async "perfil-empresa"({ datos }) {
      await api("empresas/me/", { metodo: "PATCH", cuerpo: datosEmpresa(datos) });
      await refrescar("Perfil de empresa actualizado.");
    } },
  };
}

const opciones = (lista) => [["", "---------"], ...lista];
const basicos = [
  ["tipo", "Tipo", { items: opciones(TIPOS) }],
  ["titulo", "Título", { atributos: { placeholder: "Ej. Analista de datos junior", maxlength: 255 } }],
  ["descripcion", "Descripción", { tipo: "textarea", atributos: { rows: 5, placeholder: "Funciones, requisitos y qué ofrece el puesto." } }],
  ["modalidad", "Modalidad", { items: opciones(MODALIDADES) }],
  ["ubicacion", "Ubicación", { atributos: { placeholder: "Ej. Arequipa (Cercado) / Remoto", maxlength: 160 } }],
  ["duracion_estimada", "Duración estimada", { ayuda: "Cuánto dura el puesto o contrato (no es la fecha de cierre).",
    atributos: { placeholder: "Ej. 6 meses · 1 año · Indefinido", maxlength: 120 } }],
  ["fecha_limite", "Fecha límite", { tipo: "date", ayuda: "Último día para postular." }],
  ["medio_postulacion", "Medio de postulación", { atributos: { placeholder: "https://empresa.pe/empleos ó rrhh@empresa.pe", maxlength: 255 },
    ayuda: "Un enlace de postulación o un correo para recibir CVs." }],
  ["email_contacto", "Correo de contacto", { tipo: "email", ayuda: "Correo de contacto de la empresa (anti-spam y trazabilidad)." }],
  ["no_discriminacion", "Declaro que esta convocatoria no discrimina", { tipo: "checkbox" }],
];
const detalles = [
  ["subvencion_remuneracion", "Subvención o remuneración", { tipo: "number", atributos: { min: 0, step: "0.01", placeholder: "S/ 0.00" } }],
  ["jornada_horas", "Jornada (horas semanales)", { tipo: "number", atributos: { min: 0 } }],
  ["requiere_convenio", "Requiere convenio UNSA"],
  ["ciclo_minimo", "Ciclo mínimo", { tipo: "number", atributos: { min: 0 } }],
  ["tiempo_egreso_meses", "Tiempo desde egreso (meses)", { tipo: "number", atributos: { min: 0 } }],
  ["regimen", "Régimen laboral", { atributos: { placeholder: "Ej. Régimen privado (D.L. 728)", list: "regimenes-list" } }],
  ["bases_url", "URL de bases", { tipo: "url" }],
  ["cronograma", "Cronograma", { tipo: "textarea", atributos: { rows: 3 } }],
  ["entidad_otorgante", "Entidad otorgante"],
  ["no_vinculo", "No genera vínculo laboral", { tipo: "checkbox" }],
  ["incluye_seguro", "Incluye seguro"],
  ["banda_salarial_min", "Banda salarial mínima", { tipo: "number", atributos: { min: 0, step: "0.01", placeholder: "S/ desde" } }],
  ["banda_salarial_max", "Banda salarial máxima", { tipo: "number", atributos: { min: 0, step: "0.01", placeholder: "S/ hasta" } }],
  ["salario_confidencial", "Salario confidencial", { tipo: "checkbox" }],
  ["vacantes", "Vacantes", { tipo: "number", atributos: { min: 0, placeholder: "Ej. 3" } }],
  ["beneficios", "Beneficios", { tipo: "textarea", atributos: { rows: 3, placeholder: "Ej. EPS, bonos, capacitaciones, horario flexible." } }],
  ["discapacidad", "Abierta a personas con discapacidad", { tipo: "checkbox" }],
];

function escritura(datos, editando, inicial) {
  const cuerpo = { carreras_objetivo: datos.getAll("carreras_objetivo").map(Number) };
  for (const [k, , config] of [...basicos, ...detalles]) {
    if (config?.tipo === "checkbox") {
      cuerpo[k] = datos.has(k);
    } else if (["requiere_convenio", "incluye_seguro"].includes(k)) {
      const valor = datos.get(k);
      cuerpo[k] = valor === "" || valor === null ? null : valor === "true";
    } else {
      const valor = datos.get(k);
      if (editando && !valor && ["medio_postulacion", "email_contacto", "fecha_limite"].includes(k)) continue;
      if (config?.tipo === "number") {
        if (editando || valor) {
          const decimal = k.startsWith("banda_salarial_") || k === "subvencion_remuneracion";
          if (editando && valor === "" && !(k in inicial)) continue;
          cuerpo[k] = valor ? (decimal ? valor : Number(valor)) : null;
        }
      } else cuerpo[k] = valor ?? "";
    }
  }
  return cuerpo;
}

export async function editorConvocatoria({ id }) {
  const editando = id !== "nueva";
  const recurso = "convocatorias/" + (editando ? id + "/" : "");
  const [ficha, carreras, propia] = await Promise.all([
    editando ? api(recurso) : {}, catalogo(), api("empresas/me/"),
  ]);
  const empresa = empresaVista(propia);
  const conv = editando ? convocatoriaVista(ficha, empresa) : {};
  const observada = conv.estado === "observada";
  const form = mapaCampos(campos([...basicos, ...detalles], ficha));
  form.carreras_objetivo = Object.assign(casillas("carreras_objetivo", carreras, ficha.carreras_objetivo), {
    label: "Carreras objetivo",
  });
  const pintor = editando ? v_empresas_editar_dashboard_content : v_empresas_publicar_dashboard_content;
  return {
    titulo: editando ? (observada ? "Corregir convocatoria" : "Editar convocatoria") : "Publicar convocatoria",
    rol: empresa.razon_social, seccion: editando ? "dashboard" : "publicar",
    pintar: pintor,
    datos: { conv, empresa, form, observada },
    acciones: { async "guardar-convocatoria"({ datos }) {
      const resultado = await api(recurso, {
        metodo: editando ? "PATCH" : "POST", cuerpo: escritura(datos, editando, ficha),
      });
      return editando ? "Convocatoria actualizada · " + resultado.estado : "Convocatoria enviada · " + resultado.estado;
    } },
  };
}

const ayudaTipo = {
  practica_preprofesional: "Declara el convenio UNSA y el ciclo mínimo.",
  practica_profesional: "Declara el convenio UNSA y el tiempo máximo de egreso.",
  trainee: "Indica el régimen laboral.", empleo: "Indica el régimen laboral.",
  cas: "Adjunta las bases y el cronograma.", voluntariado: "Revisa las condiciones para voluntariado.",
  beca: "Indica la entidad otorgante.", consultoria: "Indica el régimen.",
};

export function formConvocatoria() {
  return {
    tipo: "",
    criterios: ["Banda salarial visible", "Descripción completa", "Duración estimada", "Modalidad y ubicación",
      "Número de vacantes", "Beneficios", "Contacto verificable", "Apertura a discapacidad"],
    init() {
      const tipo = this.$root.querySelector("[name=tipo]");
      const actual = tipo?.querySelector("option[selected]")?.value ?? "";
      this.tipo = actual;
    },
    ayudaTipo() {
      return ayudaTipo[this.tipo] || "Completa los campos que correspondan al tipo de convocatoria.";
    },
  };
}
