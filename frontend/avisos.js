import { api } from "./api.js";
import { rutaAviso } from "./marcado.js";
import { etiqueta } from "./ui.js";
import { v_notificaciones_institucionales_dashboard_content, v_notificaciones_lista_dashboard_content } from "./notificaciones-vista.js";

const tipos = [["observada", "Observación"], ["nueva_pertinente", "Nueva oportunidad"], ["fecha_limite", "Fecha límite"],
  ["resumen", "Resumen"], ["general", "Comunicado"]];

export function avisoVista(n) {
  return { ...n, url: rutaAviso(n.url), get_tipo_display: etiqueta(tipos, n.tipo) };
}

export async function notificaciones({ ruta, refrescar }) {
  const institucional = ruta === "comunicados";
  const bandeja = await api("notificaciones/?canal=" + (institucional ? "institucionales" : "todas"));
  const items = bandeja.items.map(avisoVista);
  return {
    titulo: institucional ? "Mensajes institucionales" : "Notificaciones",
    seccion: institucional ? "mensajes" : "notificaciones",
    pintar: institucional ? v_notificaciones_institucionales_dashboard_content : v_notificaciones_lista_dashboard_content,
    datos: { ...bandeja, notificaciones: items, mensajes: items },
    acciones: {
      async "aviso-leido"({ id }) {
        await api("notificaciones/lectura/", { metodo: "PATCH", cuerpo: { ids: [id] } });
        await refrescar();
      },
      async "avisos-canal"() {
        await api("notificaciones/lectura/", { metodo: "PATCH", cuerpo: { ids: items.filter((a) => !a.leido).map((a) => a.id) } });
        await refrescar();
      },
    },
  };
}
