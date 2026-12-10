import { api, cuentaActual } from "./api.js";
import { accion, encabezado, TIPOS } from "./paginas.js";
import { aviso, bloque, el, enlace, fecha, segura, tarjetaConvocatoria, textoEstado } from "./ui.js";

export function feed() {
  const eje = bloque("section", "seccion", encabezado("Oportunidades para ti",
    "Explora convocatorias vigentes y ajusta el orden de tus recomendaciones."));
  const orden = el("select", { id: "orden" }, [
    el("option", { value: "afinidad" }, "Afinidad"),
    el("option", { value: "reciente" }, "Más recientes"),
    el("option", { value: "transparencia" }, "Transparencia"),
  ]);
  const tipo = el("select", { id: "tipo-feed" }, el("option", { value: "" }, "Todos los tipos"),
    TIPOS.map(([valor, etiqueta]) => el("option", { value: valor }, etiqueta)));
  const info = el("div", { role: "status" });
  const listado = bloque("div", "mosaico");
  const conteo = el("p", {}, "Cargando oportunidades…");
  const formulario = el("form", { class: "filtros", onsubmit: (evento) => { evento.preventDefault(); void cargar(); } },
    el("label", { for: "tipo-feed" }, "Tipo"), tipo, el("label", { for: "orden" }, "Orden"), orden,
    el("button", { type: "submit", class: "boton secundario" }, "Aplicar filtros"));
  let peticion = 0;
  async function cargar() {
    const solicitud = ++peticion;
    const query = new URLSearchParams({ orden: orden.value });
    if (tipo.value) query.set("tipo", tipo.value);
    info.replaceChildren(aviso("Cargando…"));
    try {
      const resultados = await api("matching/feed/?" + query);
      if (solicitud !== peticion) return;
      info.replaceChildren();
      conteo.textContent = resultados.total + " de " + resultados.resumen_n + " recomendadas · " + resultados.n_guardadas + " guardadas";
      listado.replaceChildren(...(resultados.items.length ? resultados.items.map((item) => bloque("div", "lista",
        tarjetaConvocatoria(item.convocatoria, [accion(item.guardada ? "Quitar guardado" : "Guardar", async () => {
          await api("convocatorias/" + item.convocatoria.id + "/guardado/", { metodo: "PUT", cuerpo: { guardada: !item.guardada } });
          await cargar();
        }, info)]),
        el("p", { class: "metrica-inline" }, "Compatibilidad " + item.match + "%"),
        el("p", { class: "atenuado" }, item.chips.join(" · "))))
        : [aviso("No hay recomendaciones para el filtro elegido.")]));
    } catch (error) {
      if (solicitud === peticion) {
        info.replaceChildren(aviso(error.message, true));
        conteo.textContent = "";
      }
    }
  }
  eje.append(formulario, conteo, info, listado);
  void cargar();
  return eje;
}

export async function detalle({ id, refrescar }) {
  const conv = await api("convocatorias/" + id + "/");
  const estado = accionesDeCuenta(conv);
  const salida = el("div", {});
  const operaciones = bloque("div", "acciones");
  if (estado.guardar) operaciones.append(accion(conv.guardada ? "Quitar guardado" : "Guardar", async () => {
    await api("convocatorias/" + id + "/guardado/", { metodo: "PUT", cuerpo: { guardada: !conv.guardada } });
    await refrescar();
  }, salida, { test: "guardar-detalle" }));
  if (conv.estado === "publicada") operaciones.append(accion("Preparar postulación", async () => {
    const r = await api("convocatorias/" + id + "/postulacion/", { metodo: "POST", cuerpo: {} });
    const destino = segura(r.destino, ["https:", "http:", "mailto:"]);
    if (!destino) throw new Error("El destino de postulación no es válido.");
    salida.replaceChildren(el("a", { href: destino, class: "boton", rel: "noopener noreferrer", target: "_blank" },
      "Abrir el medio de postulación"));
  }, salida, { secundario: false }));
  return bloque("section", "seccion",
    encabezado(conv.titulo, conv.empresa.nombre + " · " + textoEstado(conv.estado)),
    bloque("article", "tarjeta", el("p", {}, [textoEstado(conv.tipo), textoEstado(conv.modalidad), conv.ubicacion].join(" · ")),
      el("p", {}, "Fecha límite: " + fecha(conv.fecha_limite)),
      el("p", { class: "listado-detalle" }, conv.descripcion),
      conv.beneficios ? el("p", {}, "Beneficios: " + conv.beneficios) : null,
      conv.banda_salarial_min ? el("p", {}, "Banda salarial: S/ " + conv.banda_salarial_min +
        (conv.banda_salarial_max ? " a S/ " + conv.banda_salarial_max : "")) : null,
      el("p", { class: "metrica-inline" }, "Transparencia " + conv.transparencia_pct + "%"),
      el("p", {}, "Compatibilidad " + conv.match + "%"),
      conv.motivos.length ? el("ul", {}, conv.motivos.map((m) => el("li", {}, m))) : null),
    operaciones, salida);
}

function accionesDeCuenta(conv) {
  return { guardar: cuentaActual()?.rol === "egresado" && conv.estado === "publicada" };
}

export async function listaConvocatorias({ ruta }) {
  const guardadas = ruta === "guardadas";
  const lista = await api("convocatorias/" + ruta + "/");
  return bloque("section", "seccion", encabezado(guardadas ? "Convocatorias guardadas" : "Historial de visitas"),
    lista.length ? bloque("div", "mosaico", lista.map((conv) => tarjetaConvocatoria(conv)))
      : aviso(guardadas ? "Todavía no has guardado convocatorias." : "Todavía no has consultado convocatorias."),
    enlace("Explorar oportunidades", "#/feed"));
}
