import { api } from "./api.js";
import { catalogo } from "./paginas.js";
import { convocatoriaVista } from "./ui.js";
import { v_core_panel_admin_dashboard_content, v_core_panel_admin_topbar_actions, v_core_revisar_dashboard_content } from "./gestion-vista.js";

const representacionDuplicada = (d) => [{ id: d.convocatoria_id, titulo: "Convocatoria " + d.convocatoria_id }, d.similitud];

export async function bandeja({ query, refrescar }) {
  const q = query.get("q") || "";
  const filtro = query.get("filtro") || "todas";
  const orden = query.get("orden") || "antiguedad";
  const datos = await api("admin/convocatorias/?" + new URLSearchParams({ q, filtro, orden }));
  const items = datos.bandeja.map((i) => ({
    ...i, conv: convocatoriaVista(i.convocatoria), duplicados: i.duplicados.map(representacionDuplicada),
    aprobable: i.convocatoria.estado === "pendiente" && !i.alertas.length,
  }));
  return {
    titulo: "Bandeja de revisión", rol: "Bolsa de Trabajo", seccion: "panel",
    pintar: v_core_panel_admin_dashboard_content, topbar: v_core_panel_admin_topbar_actions,
    datos: { ...datos, bandeja: items, q, filtro, orden,
      ids_limpias: JSON.stringify(items.filter((i) => i.aprobable).map((i) => i.conv.id)) },
    acciones: {
      "filtro-admin"({ datos }) { location.hash = "/moderacion?" + new URLSearchParams(datos); },
      async "aprobar-lote"({ datos }) {
        const ids = datos.getAll("ids").map(Number);
        if (!ids.length) throw new Error("Selecciona al menos una convocatoria.");
        const resultado = await api("admin/convocatorias/aprobacion-lote/", { metodo: "POST", cuerpo: { ids } });
        await refrescar(resultado.aprobadas.length + " aprobadas y " + resultado.omitidas.length + " omitidas.");
      },
      async "aprobar-directo"({ id }) {
        await api("admin/convocatorias/" + id + "/revision/", { metodo: "POST", cuerpo: { accion: "aprobar" } });
        await refrescar("Convocatoria aprobada.");
      },
    },
  };
}

export async function revisar({ id, refrescar }) {
  const [data, carreras] = await Promise.all([api("admin/convocatorias/" + id + "/"), catalogo()]);
  const conv = convocatoriaVista(data.convocatoria);
  if (!conv.empresa.razon_social) conv.empresa.razon_social = conv.empresa.nombre;
  return {
    titulo: "Revisar convocatoria", rol: "Bolsa de Trabajo", seccion: "panel", pintar: v_core_revisar_dashboard_content,
    datos: { ...data, conv, duplicados: data.duplicados.map(representacionDuplicada),
      carreras_objetivo: carreras.filter(([id]) => conv.carreras_objetivo.includes(id)).map(([, nombre]) => nombre),
      puede_aprobar: conv.estado === "pendiente",
      puede_observar: ["pendiente", "publicada"].includes(conv.estado),
      puede_rechazar: ["pendiente", "observada"].includes(conv.estado),
    },
    acciones: { async revision({ datos }) {
      const cuerpo = { accion: datos.get("accion"), comentario: datos.get("comentario") ?? "" };
      const r = await api("admin/convocatorias/" + id + "/revision/", { metodo: "POST", cuerpo });
      await refrescar("Revisión guardada · " + r.estado);
    } },
  };
}
