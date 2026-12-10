import { api } from "./api.js";
import { destinoSeguro, texto } from "./marcado.js";
import { catalogo } from "./paginas.js";
import { convocatoriaVista } from "./ui.js";
import {
  v_convocatorias_detalle_dashboard_content, v_usuarios_dashboard_dashboard_content,
  v_usuarios_guardadas_dashboard_content, v_usuarios_historial_dashboard_content,
} from "./talento-vista.js";

function oportunidades(items) {
  return items.map((item) => ({ ...item, conv: convocatoriaVista(item.convocatoria) }));
}

function guardarDe(guardadas, refrescar) {
  return async ({ id }) => {
    await api("convocatorias/" + id + "/guardado/", { metodo: "PUT", cuerpo: { guardada: !guardadas.has(id) } });
    await refrescar();
  };
}

export async function feed({ query, refrescar }) {
  const orden = query.get("orden") || "afinidad";
  const tipo = query.get("tipo") || "";
  const filtro = new URLSearchParams({ orden });
  if (tipo) filtro.set("tipo", tipo);
  const [datos, talento, carreras] = await Promise.all([
    api("matching/feed/?" + filtro), api("usuarios/me/perfil/"), catalogo(),
  ]);
  const guardadas_ids = datos.items.filter((i) => i.guardada).map((i) => i.convocatoria.id);
  return {
    titulo: "Panel del egresado", seccion: "dashboard", pintar: v_usuarios_dashboard_dashboard_content,
    datos: {
      ...datos, orden, tipo, total: datos.resumen_n, items: oportunidades(datos.items), guardadas_ids,
      talento: { ...talento, cred_activa: talento.credencial_publica.activa },
      completitud: talento.completitud, carrera: { nombre: carreras.find(([id]) => id === talento.carrera_id)?.[1] },
    },
    acciones: {
      "guardar-convocatoria-usuario": guardarDe(new Set(guardadas_ids), refrescar),
      "filtro-feed"({ datos }) {
        location.hash = "/feed?" + new URLSearchParams(datos);
      },
    },
  };
}

export async function listaConvocatorias({ ruta, refrescar }) {
  const guardadas = ruta === "guardadas";
  const [lista, fijadas, resumen] = await Promise.all([
    api("convocatorias/" + ruta + "/"),
    guardadas ? null : api("convocatorias/guardadas/"),
    api("matching/feed/"),
  ]);
  const porId = new Map(resumen.items.map((item) => [item.convocatoria.id, item]));
  const ids = (fijadas ?? lista).map((c) => c.id);
  const items = oportunidades(lista.map((c) => porId.get(c.id) ?? { convocatoria: c }));
  return {
    titulo: guardadas ? "Convocatorias guardadas" : "Historial de vistas", seccion: ruta,
    pintar: guardadas ? v_usuarios_guardadas_dashboard_content : v_usuarios_historial_dashboard_content,
    datos: { items, guardadas_ids: ids },
    acciones: { "guardar-convocatoria-usuario": guardarDe(new Set(ids), refrescar) },
  };
}

export async function detalle({ id, cuenta, refrescar }) {
  const [ficha, carreras] = await Promise.all([api("convocatorias/" + id + "/"), catalogo()]);
  return {
    titulo: "Convocatoria", seccion: "dashboard", pintar: v_convocatorias_detalle_dashboard_content,
    datos: {
      conv: convocatoriaVista(ficha), match: ficha.match, chips: ficha.chips, guardada: ficha.guardada,
      carreras_objetivo: carreras.filter(([id]) => ficha.carreras_objetivo.includes(id)).map(([, nombre]) => nombre),
      puede_guardar: cuenta.rol === "egresado" && ficha.estado === "publicada",
      puede_postular: ficha.estado === "publicada",
    },
    acciones: {
      "guardar-convocatoria-usuario": guardarDe(new Set(ficha.guardada ? [ficha.id] : []), refrescar),
      async postular({ salida }) {
        const r = await api("convocatorias/" + id + "/postulacion/", { metodo: "POST", cuerpo: {} });
        const destino = destinoSeguro(r.destino, ["https:", "http:", "mailto:"]);
        if (!destino) throw new Error("El medio de postulación no está disponible.");
        salida.innerHTML = '<a href="' + texto(destino) + '" target="_blank" rel="noopener noreferrer" ' +
          'class="block rounded-xl bg-granate-700 px-5 py-3 text-center font-semibold text-white">Abrir el medio de postulación</a>';
      },
    },
  };
}
