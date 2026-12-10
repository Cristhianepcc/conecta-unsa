import { api, backend } from "./api.js";
import { accion, encabezado } from "./paginas.js";
import { aviso, bloque, el, enlace, fecha, formulario, metricas, segura, textoEstado } from "./ui.js";

function rutaAviso(url) {
  if (!url) return null;
  const valor = segura(backend(url));
  if (!valor) return null;
  const destino = new URL(valor);
  if (destino.origin !== new URL(backend("/")).origin) return valor;
  const ruta = destino.pathname;
  const conv = ruta.match(/^\/convocatorias\/(\d+)\/?$/);
  if (conv) return "#/convocatorias/" + conv[1];
  const editar = ruta.match(/^\/empresas\/convocatoria\/(\d+)\/editar\/?$/);
  if (editar) return "#/empresa/convocatorias/" + editar[1];
  const revisar = ruta.match(/^\/panel-admin\/convocatoria\/(\d+)\/?$/);
  if (revisar) return "#/moderacion/" + revisar[1];
  const credencial = ruta.match(/^\/usuarios\/credencial\/([\w-]+)\/?$/);
  if (credencial) return "#/credenciales-publicas/" + credencial[1];
  const equivalencias = [
    ["/usuarios/dashboard/", "#/feed"], ["/usuarios/perfil/", "#/perfil"], ["/empresas/dashboard/", "#/empresa"],
    ["/panel-admin/", "#/moderacion"], ["/notificaciones/", "#/notificaciones"],
    ["/usuarios/guardadas/", "#/guardadas"], ["/usuarios/historial/", "#/historial"],
    ["/empresas/perfil/", "#/empresa/perfil"], ["/empresas/publicar/", "#/empresa/convocatorias/nueva"],
  ];
  return equivalencias.find(([legacy]) => legacy === ruta)?.[1] ?? (
    ["/como-funciona/", "/privacidad/", "/terminos/"].includes(ruta) ? valor : null
  );
}

export async function notificaciones({ ruta, refrescar }) {
  const institucional = ruta === "comunicados";
  const data = await api("notificaciones/?canal=" + (institucional ? "institucionales" : "todas"));
  const salida = el("div", {});
  return bloque("section", "seccion", encabezado(institucional ? "Mensajes institucionales" : "Notificaciones",
    data.sin_leer + " sin leer"),
    bloque("div", "acciones", enlace(institucional ? "Todo el buzón" : "Mensajes institucionales",
      institucional ? "#/notificaciones" : "#/comunicados", "boton secundario"),
    accion(institucional ? "Marcar comunicados visibles" : "Marcar todo el buzón", async () => {
      const cuerpo = institucional ? { ids: data.items.filter((x) => !x.leido).map((x) => x.id) } : {};
      await api("notificaciones/lectura/", { metodo: "PATCH", cuerpo });
      await refrescar();
    }, salida)),
    salida,
    data.items.length ? bloque("div", "lista", data.items.map((item) => {
      const ruta = rutaAviso(item.url);
      return bloque("article", "tarjeta fila", el("div", {},
        el("p", { class: "etiqueta" }, item.leido ? "Leída" : "Sin leer"),
        el("p", {}, item.mensaje), el("small", {}, fecha(item.creado_en))),
      bloque("div", "acciones", ruta ? enlace("Ver detalle", ruta, "boton secundario") : null,
        item.leido ? null : accion("Marcar como leída", async () => {
          await api("notificaciones/lectura/", { metodo: "PATCH", cuerpo: { ids: [item.id] } });
          await refrescar();
        }, salida, { test: "marcar-aviso" })));
    })) : aviso("No hay mensajes en este canal."));
}

export function bandeja() {
  const pagina = bloque("section", "seccion", encabezado("Bandeja de revisión",
    "Consulta alertas y revisa las convocatorias pendientes u observadas."));
  const salida = el("div", {});
  const indicadores = el("div", {});
  const lista = bloque("div", "lista");
  const filtros = el("form", { class: "filtros" },
    el("label", { for: "busqueda" }, "Buscar convocatoria"),
    el("input", { id: "busqueda", name: "q", type: "search", placeholder: "Título o empresa" }),
    el("label", { for: "filtro" }, "Estado o alerta"),
    el("select", { id: "filtro", name: "filtro" }, ["todas", "pendiente", "observada", "duplicado", "limpias"].map((valor) =>
      el("option", { value: valor }, textoEstado(valor)))),
    el("label", { for: "orden-moderacion" }, "Orden"),
    el("select", { id: "orden-moderacion", name: "orden" },
      el("option", { value: "antiguedad" }, "Antigüedad"), el("option", { value: "riesgo" }, "Riesgo")),
    el("button", { type: "submit", class: "boton secundario" }, "Buscar"));
  let generacion = 0;
  async function cargar() {
    const consulta = ++generacion;
    salida.replaceChildren(aviso("Cargando bandeja…"));
    try {
      const data = await api("admin/convocatorias/?" + new URLSearchParams(new FormData(filtros)));
      if (consulta !== generacion) return;
      salida.replaceChildren();
      indicadores.replaceChildren(metricas(data.metricas, {
        recibidas: "Recibidas", pendientes: "Pendientes", validadas: "Publicadas", duplicados: "Con duplicados",
        indice_transparencia: "Índice de transparencia",
      }));
      lista.replaceChildren(...(data.bandeja.length ? data.bandeja.map((item) => {
        const conv = item.convocatoria;
        const id = "aprobar-" + conv.id;
        return bloque("article", "tarjeta fila",
          el("div", {}, el("label", { for: id }, "Seleccionar para aprobación"),
            el("input", { type: "checkbox", id, value: conv.id, disabled: item.alertas.length > 0 || conv.estado !== "pendiente" }),
            el("h3", {}, conv.titulo), el("p", {}, conv.empresa.nombre + " · " + textoEstado(conv.estado)),
            el("p", { class: "atenuado" }, "Riesgo " + item.riesgo + " · " + item.dias + " días en bandeja"),
            el("p", {}, item.alertas.length ? item.alertas.map(textoEstado).join(", ") : "Sin alertas")),
          enlace("Revisar", "#/moderacion/" + conv.id, "boton secundario"));
      }) : [aviso("No hay convocatorias para esos filtros.")]));
    } catch (error) {
      if (consulta === generacion) salida.replaceChildren(aviso(error.message, true));
    }
  }
  filtros.addEventListener("submit", (evento) => { evento.preventDefault(); void cargar(); });
  pagina.append(indicadores, filtros, lista, accion("Aprobar selección", async () => {
    const ids = [...lista.querySelectorAll("input:checked")].map((nodo) => Number(nodo.value));
    if (!ids.length) throw new Error("Selecciona al menos una convocatoria.");
    const estados = await api("admin/convocatorias/aprobacion-lote/", { metodo: "POST", cuerpo: { ids } });
    await cargar();
    return estados.aprobadas.length + " aprobadas y " + estados.omitidas.length + " omitidas.";
  }, salida, { secundario: false }), salida);
  void cargar();
  return pagina;
}

export async function revisar({ id }) {
  const respuesta = await api("admin/convocatorias/" + id + "/");
  const conv = respuesta.convocatoria;
  const cont = bloque("section", "seccion", encabezado("Revisar convocatoria", conv.titulo),
    el("p", {}, conv.empresa.nombre + " · " + textoEstado(conv.estado)),
    el("p", {}, "Transparencia " + conv.transparencia_pct + "%"),
    el("p", { class: "listado-detalle" }, conv.descripcion),
    conv.comentario_revision ? aviso(conv.comentario_revision) : null,
    el("p", {}, respuesta.alertas.length ? "Alertas: " + respuesta.alertas.map(textoEstado).join(", ") : "Sin alertas"),
    respuesta.faltantes.length ? el("ul", {}, respuesta.faltantes.map((f) => el("li", {}, f))) : null,
    respuesta.duplicados.length ? el("ul", {}, respuesta.duplicados.map((d) =>
      el("li", {}, "Convocatoria " + d.convocatoria_id + " · similitud " + d.similitud))) : null);
  const acciones = {
    pendiente: [["aprobar", "Aprobar"], ["observar", "Observar"], ["rechazar", "Rechazar"]],
    observada: [["rechazar", "Rechazar"]], publicada: [["observar", "Observar"]],
  }[conv.estado] ?? [];
  if (acciones.length) cont.append(formulario([
    { nombre: "accion", etiqueta: "Decisión", tipo: "select", items: acciones, requerido: true },
    { nombre: "comentario", etiqueta: "Comentario de revisión", tipo: "textarea" },
  ], async (valores) => {
    const resultado = await api("admin/convocatorias/" + id + "/revision/", { metodo: "POST", cuerpo: valores });
    cont.replaceChildren(encabezado("Revisión guardada"),
      aviso("Estado de la convocatoria: " + textoEstado(resultado.estado)),
      enlace("Volver a la bandeja", "#/moderacion", "boton"));
  }, { boton: "Guardar decisión" }));
  cont.append(enlace("Volver a la bandeja", "#/moderacion"));
  return cont;
}
