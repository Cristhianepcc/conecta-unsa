import { api, actualizarCuenta, iniciarDemo, iniciarEmpresa, iniciarGoogle } from "./api.js";
import { html } from "./marcado.js";
import { aviso, campo, casillas, convocatoriaVista, CREDENCIALES, ESTADOS, etiqueta, FRECUENCIAS, TIPOS } from "./ui.js";
import { v_core_home_content, v_usuarios_login_content } from "./publico-vista.js";
import {
  v_usuarios_completar_perfil_content, v_usuarios_credencial_config_dashboard_content,
  v_usuarios_credencial_publica_content, v_usuarios_perfil_dashboard_content,
} from "./talento-vista.js";

export function ubicacion(cuenta) {
  return {
    "completar-perfil": "#/perfil", "dashboard-egresado": "#/feed",
    "dashboard-empresa": "#/empresa", "panel-admin": "#/moderacion",
  }[cuenta?.destino] ?? "#/";
}

export async function catalogo() {
  const { carreras } = await api("taxonomia/");
  return carreras.map(({ id, nombre }) => [id, nombre]);
}

export async function inicio() {
  const datos = await api("inicio/", { sesion: false });
  return {
    titulo: "CONECTA UNSA — Encuentra tu oportunidad laboral ideal", pintar: v_core_home_content,
    datos: { ...datos, destacadas: datos.destacadas.map((ficha) => convocatoriaVista(ficha)) },
  };
}

export async function login() {
  const portada = await api("inicio/", { sesion: false }).catch(() => null);
  return {
    titulo: "Iniciar sesión", layout: "libre", pintar: v_usuarios_login_content,
    datos: { demo: portada?.demo_habilitada, form_empresa: [
      campo("username", "Usuario", { requerido: true, atributos: { autocomplete: "username", maxlength: 150 } }),
      campo("password", "Contraseña", { tipo: "password", requerido: true, atributos: { autocomplete: "current-password" } }),
    ] },
    acciones: {
      async "login-empresa"({ datos }) {
        location.hash = ubicacion(await iniciarEmpresa(datos.get("username"), datos.get("password")));
      },
      async "login-demo"({ datos }) {
        location.hash = ubicacion(await iniciarDemo(datos.get("rol"), datos.get("password")));
      },
    },
  };
}

export async function google() {
  try {
    location.hash = ubicacion(await iniciarGoogle());
    return { titulo: "Acceso institucional", pintar: () => aviso("Sesión institucional iniciada.") };
  } catch (error) {
    return {
      titulo: "Acceso institucional",
      pintar: () => '<section class="shell py-10"><h1 class="mb-5 text-2xl font-semibold">Acceso institucional</h1>' +
        aviso(error.message, true) + '<a href="#/login" class="text-granate-700 underline">Volver al inicio de sesión</a></section>',
    };
  }
}

const opciones = (items, placeholder = "---------") => [["", placeholder], ...items];
const iconosCredencial = {
  idioma: "languages", tesis: "file-text", articulo: "file-text", voluntariado: "heart-handshake",
  representacion: "users", practica_convalidada: "briefcase", beca: "award", olimpiada: "trophy",
  intercambio: "globe", incubadora_jaku: "rocket", taller: "graduation-cap", evento: "calendar-days",
};

function credencialVista(c) {
  return { ...c, get_tipo_display: etiqueta(CREDENCIALES, c.tipo),
    editable: c.fuente === "autodeclarado", verificada: c.fuente === "verificado" };
}

export async function perfil({ cuenta, refrescar }) {
  const [actual, carreras] = await Promise.all([api("usuarios/me/perfil/"), catalogo()]);
  const estado = campo("estado_academico", "Estado académico", {
    items: cuenta.perfil_completo ? opciones(ESTADOS) : ESTADOS, valor: actual.estado_academico,
    deshabilitado: actual.identidad_verificada,
  });
  const carrera = campo("carrera", "Carrera", {
    items: opciones(carreras, cuenta.perfil_completo ? "---------" : "Selecciona tu carrera"),
    name: "carrera_id", valor: actual.carrera_id, deshabilitado: actual.identidad_verificada,
  });
  if (!cuenta.perfil_completo) {
    return {
      titulo: "Completa tu perfil", layout: "publico", pintar: v_usuarios_completar_perfil_content,
      datos: { form: { carrera, estado_academico: estado } },
      acciones: { async alta({ datos }) {
        const cuerpo = Object.fromEntries(["consentimiento_datos", "consentimiento_matching", "consentimiento_credencial_publica"]
          .map((k) => [k, datos.has(k)]));
        if (datos.get("dni")) cuerpo.dni = datos.get("dni");
        if (datos.get("carrera_id")) cuerpo.carrera_id = Number(datos.get("carrera_id"));
        if (datos.get("estado_academico")) cuerpo.estado_academico = datos.get("estado_academico");
        await api("usuarios/me/perfil/", { metodo: "PUT", cuerpo });
        await actualizarCuenta();
        await refrescar();
      } },
    };
  }
  const credenciales = actual.credenciales.map(credencialVista);
  return {
    titulo: "Mi perfil de talento", seccion: "perfil", pintar: v_usuarios_perfil_dashboard_content,
    datos: {
      talento: { get_estado_academico_display: etiqueta(ESTADOS, actual.estado_academico) },
      carrera: { nombre: carreras.find(([id]) => id === actual.carrera_id)?.[1] },
      completitud: actual.completitud, credenciales,
      pref_form: {
        carrera, estado_academico: estado,
        carreras_extra: casillas("carreras_extra", carreras, actual.carreras_extra),
        frecuencia: campo("frecuencia", "Frecuencia de notificación", { items: FRECUENCIAS, valor: actual.frecuencia }),
      },
      cred_form: {
        tipo: campo("tipo", "Tipo", { items: opciones(CREDENCIALES), requerido: true }),
        detalle: campo("detalle", "Detalle (nombre / nivel / fecha)", { atributos: { maxlength: 255 } }),
        visible_para_empresas: campo("visible_para_empresas", "Visible", { tipo: "checkbox" }),
      },
      tipos_estado: TIPOS.map(([value, label]) => ({ value, label,
        estado: actual.tipos_preferidos.includes(value) ? "preferido" :
          actual.categorias_silenciadas.includes(value) ? "silenciado" : "normal" })),
    },
    acciones: {
      async preferencias({ datos }) {
        const cuerpo = {
          carreras_extra: datos.getAll("carreras_extra").map(Number), frecuencia: datos.get("frecuencia"),
          tipos_preferidos: TIPOS.filter(([k]) => datos.get("tipo_" + k) === "preferido").map(([k]) => k),
          categorias_silenciadas: TIPOS.filter(([k]) => datos.get("tipo_" + k) === "silenciado").map(([k]) => k),
        };
        if (datos.has("carrera_id")) cuerpo.carrera_id = datos.get("carrera_id") ? Number(datos.get("carrera_id")) : null;
        if (datos.has("estado_academico")) cuerpo.estado_academico = datos.get("estado_academico") || null;
        await api("usuarios/me/preferencias/", { metodo: "PATCH", cuerpo });
        return "Preferencias guardadas.";
      },
      async "agregar-credencial"({ datos }) {
        const cuerpo = { tipo: datos.get("tipo"), detalle: datos.get("detalle"),
          visible_para_empresas: datos.has("visible_para_empresas") };
        await api("usuarios/me/credenciales/", { metodo: "POST", cuerpo });
        await refrescar();
      },
      async "eliminar-credencial"({ id }) {
        await api("usuarios/me/credenciales/" + id + "/", { metodo: "DELETE" });
        await refrescar();
      },
    },
  };
}

export async function credencialPropia({ refrescar }) {
  const ficha = await api("usuarios/me/perfil/");
  const visibles = ficha.credenciales.filter((c) => c.visible_para_empresas).map(credencialVista);
  async function cambiar(activa) {
    await api("usuarios/me/credencial-publica/", { metodo: "PUT", cuerpo: { activa } });
    await refrescar();
  }
  return {
    titulo: "Credencial pública", seccion: "perfil", pintar: v_usuarios_credencial_config_dashboard_content,
    datos: { talento: { cred_activa: ficha.credencial_publica.activa, cred_slug: ficha.credencial_publica.slug },
      visibles, ocultas: ficha.credenciales.length - visibles.length },
    acciones: { "publicar-credencial": () => cambiar(true), "revocar-credencial": () => cambiar(false) },
  };
}

export async function credencialPublica({ id }) {
  const ficha = await api("usuarios/credenciales-publicas/" + encodeURIComponent(id) + "/", { sesion: false });
  const enlace = new URL(location.href);
  enlace.hash = "/credenciales-publicas/" + encodeURIComponent(ficha.slug);
  const qr = window.qrcode?.(0, "M");
  if (qr) {
    qr.addData(enlace.href);
    qr.make();
  }
  return {
    titulo: "Credencial de " + ficha.nombre, layout: "constancia", pintar: v_usuarios_credencial_publica_content,
    datos: {
      talento: { usuario: { get_full_name: ficha.nombre, date_joined: ficha.emitida_en },
        identidad_verificada: ficha.identidad_verificada,
        get_estado_academico_display: etiqueta(ESTADOS, ficha.estado_academico) },
      carrera: { nombre: ficha.carrera },
      credenciales: ficha.credenciales.map((c) => ({
        icono: iconosCredencial[c.tipo] ?? "badge-check", obj: credencialVista(c),
      })),
      url_publica: enlace.href, verificada_en: ficha.verificada_en,
      qr_svg: qr ? html(qr.createSvgTag({ cellSize: 4, margin: 4, scalable: true })) : "QR no disponible",
      codigo: ficha.codigo,
    },
  };
}

export function perfilDni() {
  return {
    consentAbierto: true, cDatos: false, cMatching: false, dni: "", estado: "", resultado: {}, timer: null,
    destroy() { clearTimeout(this.timer); },
    alValidar() {
      clearTimeout(this.timer);
      const dni = this.dni.replace(/\D/g, "").slice(0, 8);
      this.dni = dni;
      this.estado = dni.length === 8 ? "validando" : "";
      this.bloquear(false);
      if (dni.length === 8) this.timer = setTimeout(() => this.consultar(dni), 300);
    },
    async consultar(dni) {
      try {
        const datos = await api("integraciones/validar-dni/?dni=" + encodeURIComponent(dni));
        if (this.dni !== dni) return;
        this.resultado = datos;
        this.estado = datos.estado;
        if (datos.estado === "validado") {
          this.$root.querySelector("#id_carrera_id").value = datos.carrera_id;
          this.$root.querySelector("#id_estado_academico").value = datos.estado_academico;
          this.bloquear(true);
        }
      } catch (error) {
        if (this.dni === dni) this.estado = error.status === 400 ? "formato" : "error";
      }
    },
    bloquear(estado) {
      for (const id of ["#id_carrera_id", "#id_estado_academico"]) {
        const campo = this.$root.querySelector(id);
        campo.disabled = estado;
        campo.classList.toggle("bg-slate-100", estado);
        campo.classList.toggle("cursor-not-allowed", estado);
      }
    },
  };
}
