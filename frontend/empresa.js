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
      convocatorias: panel.convocatorias.map((c) => ({
        ...convocatoriaVista(c, empresa), faltan_transp: c.desglose_transparencia.filter((item) => !item.presente),
      })),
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

function escritura(datos) {
  const cuerpo = { carreras_objetivo: datos.getAll("carreras_objetivo").map(Number) };
  for (const [k, , config] of [...basicos, ...detalles]) {
    if (config?.tipo === "checkbox") {
      cuerpo[k] = datos.has(k);
    } else if (["requiere_convenio", "incluye_seguro"].includes(k)) {
      const valor = datos.get(k);
      cuerpo[k] = valor === "" || valor === null ? null : valor === "true";
    } else {
      const valor = datos.get(k);
      if (config?.tipo === "number") {
        const decimal = k.startsWith("banda_salarial_") || k === "subvencion_remuneracion";
        cuerpo[k] = valor ? (decimal ? valor : Number(valor)) : null;
      } else cuerpo[k] = valor ?? "";
    }
  }
  return cuerpo;
}

export async function editorConvocatoria({ id }) {
  const editando = id !== "nueva";
  const recurso = "convocatorias/" + (editando ? id + "/" : "");
  const [ficha, carreras, propia] = await Promise.all([
    editando ? api(recurso + "edicion/") : {}, catalogo(), api("empresas/me/"),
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
        metodo: editando ? "PATCH" : "POST", cuerpo: escritura(datos),
      });
      return editando ? "Convocatoria actualizada · " + resultado.estado : "Convocatoria enviada · " + resultado.estado;
    } },
  };
}

const ayudaTipo = {
  practica_preprofesional: "Declara el convenio UNSA y el ciclo mínimo. La subvención no puede ser menor a la RMV.",
  practica_profesional: "Declara el convenio UNSA y el tiempo máximo de egreso. La subvención no puede ser menor a la RMV.",
  trainee: "Indica el régimen laboral. La remuneración no puede ser menor a la RMV.",
  empleo: "Indica el régimen laboral. La remuneración no puede ser menor a la RMV.",
  cas: "Adjunta las bases y el cronograma; el honorario es libre.",
  voluntariado: "No requiere campos adicionales: el voluntariado no admite remuneración.",
  beca: "Indica la entidad otorgante y el monto de la beca.",
  consultoria: "Indica el régimen; el honorario es libre y no genera vínculo laboral.",
};

const camposBorrador = [
  "tipo", "titulo", "descripcion", "duracion_estimada", "modalidad", "ubicacion", "fecha_limite",
  "no_discriminacion", "vacantes", "banda_salarial_min",
  "banda_salarial_max", "salario_confidencial", "beneficios", "medio_postulacion", "email_contacto", "discapacidad",
];
const etiquetasCampos = Object.fromEntries([...basicos, ...detalles].map(([campo, etiqueta]) => [campo, etiqueta]));
etiquetasCampos.banda_salarial = "Rango salarial o marcar confidencial";

export function formConvocatoria() {
  return {
    tipo: "", evaluacion: null, error: "", timer: null, revision: 0, evaluando: true,
    init() {
      this.tipo = this.$root.elements.tipo.value;
      this.programarEvaluacion();
    },
    destroy() {
      clearTimeout(this.timer);
      this.revision++;
    },
    programarEvaluacion(campo) {
      if (campo && !camposBorrador.includes(campo)) return;
      clearTimeout(this.timer);
      this.evaluando = true;
      const revision = ++this.revision;
      this.timer = setTimeout(() => this.evaluar(revision), 250);
    },
    async evaluar(revision) {
      const borrador = escritura(new FormData(this.$root));
      const cuerpo = Object.fromEntries(camposBorrador.map((campo) => [campo, borrador[campo]]));
      cuerpo.fecha_limite ||= null;
      const id = this.$root.dataset.convocatoria;
      if (id) cuerpo.convocatoria_id = Number(id);
      try {
        const evaluacion = await api("convocatorias/transparencia/", { metodo: "POST", cuerpo });
        if (revision === this.revision) {
          this.evaluacion = evaluacion;
          this.error = "";
        }
      } catch (error) {
        if (revision === this.revision) {
          this.evaluacion = null;
          this.error = error.message;
        }
      } finally {
        if (revision === this.revision) this.evaluando = false;
      }
    },
    get proximo() {
      const criterio = this.evaluacion?.desglose_transparencia.find((item) => !item.presente);
      return criterio ? "Mejora más rápida: " + criterio.etiqueta + " (+" + criterio.puntos + "%)" : "";
    },
    get faltan() {
      return this.evaluacion?.faltantes.map((campo) => etiquetasCampos[campo] ?? campo) ?? [];
    },
    get listo() {
      return !this.evaluando && (this.evaluacion ? !this.faltan.length : Boolean(this.error));
    },
    get colores() {
      return {
        alta: { texto: "text-exito", fondo: "bg-exito", nivel: "Nivel alto" },
        media: { texto: "text-alerta", fondo: "bg-alerta", nivel: "Nivel medio" },
        baja: { texto: "text-peligro", fondo: "bg-peligro", nivel: "Nivel bajo" },
      }[this.evaluacion?.etiqueta_transparencia?.toLowerCase()] ?? { texto: "text-slate-700", fondo: "" };
    },
    ayudaTipo() {
      return ayudaTipo[this.tipo] || "Completa lo que aplique a tu tipo de convocatoria (algunos son obligatorios por ley).";
    },
  };
}
