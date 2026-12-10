export function el(etiqueta, atributos = {}, ...hijos) {
  const nodo = document.createElement(etiqueta);
  for (const [clave, valor] of Object.entries(atributos)) {
    if (valor === undefined || valor === null || valor === false) continue;
    if (clave.startsWith("on") && typeof valor === "function") nodo.addEventListener(clave.slice(2), valor);
    else nodo.setAttribute(clave, valor === true ? "" : valor);
  }
  nodo.append(...hijos.flat(Infinity).filter((hijo) => hijo !== undefined && hijo !== null && hijo !== false));
  return nodo;
}

export const enlace = (texto, ruta, clase) => el("a", { href: ruta, class: clase }, texto);
export const bloque = (etiqueta, clase, ...contenido) => el(etiqueta, { class: clase }, contenido);

export function segura(valor, protocolos = ["https:", "http:"]) {
  try {
    const url = new URL(valor, window.location.origin);
    return protocolos.includes(url.protocol) ? url.href : null;
  } catch {
    return null;
  }
}

export function textoEstado(valor) {
  return (valor ?? "").replaceAll("_", " ");
}

export function fecha(valor) {
  if (!valor) return "Sin fecha";
  return new Intl.DateTimeFormat("es-PE", { dateStyle: "medium", timeZone: "America/Lima" })
    .format(new Date(valor.length === 10 ? valor + "T12:00:00-05:00" : valor));
}

export function aviso(texto, error = false) {
  return el("p", { class: error ? "aviso error" : "aviso", role: error ? "alert" : "status" }, texto);
}

export function formulario(campos, accion, { boton = "Guardar", inicial = {} } = {}) {
  const salida = el("div", { role: "status", "aria-live": "polite" });
  const inicio = {};
  const form = el("form", { class: "formulario" });
  for (const campo of campos) {
    const { nombre, etiqueta, tipo = "text", items = [], requerido, ayuda, omitirVacio } = campo;
    const valor = inicial[nombre];
    const id = "campo-" + nombre.replaceAll(".", "-");
    let input;
    if (tipo === "select" || tipo === "multiple") {
      input = el("select", { id, name: nombre, multiple: tipo === "multiple", required: requerido });
      if (tipo === "select") input.append(el("option", { value: "" }, "Selecciona una opción"));
      for (const [clave, texto] of items) input.append(el("option", { value: clave }, texto));
      const seleccion = new Set((Array.isArray(valor) ? valor : [valor]).map(String));
      for (const opcion of input.options) opcion.selected = seleccion.has(opcion.value);
    } else if (tipo === "textarea") {
      input = el("textarea", { id, name: nombre, rows: 4, required: requerido }, valor ?? "");
    } else {
      input = el("input", {
        id, name: nombre, type: tipo, required: requerido, checked: tipo === "checkbox" && valor,
        value: ["file", "checkbox"].includes(tipo) ? undefined : valor, accept: campo.accept,
        min: campo.min, step: campo.step, maxlength: campo.maxlength, autocomplete: campo.autocomplete,
      });
    }
    input.disabled = Boolean(campo.soloLectura);
    if (tipo !== "select" && tipo !== "multiple" && tipo !== "file" && tipo !== "checkbox") input.value = valor ?? "";
    const descripcion = ayuda ? el("small", { id: id + "-ayuda" }, ayuda) : null;
    if (descripcion) input.setAttribute("aria-describedby", descripcion.id);
    const grupo = el("div", { class: tipo === "checkbox" ? "campo verificacion" : "campo" },
      el("label", { for: id }, etiqueta), input, descripcion);
    inicio[nombre] = { input, campo, grupo, omitirVacio };
    form.append(grupo);
  }
  const enviar = el("button", { type: "submit", class: "boton" }, boton);
  form.append(enviar, salida);
  form.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    enviar.disabled = true;
    form.setAttribute("aria-busy", "true");
    salida.replaceChildren(aviso("Procesando solicitud…"));
    const valores = {}, archivos = {};
    for (const [nombre, info] of Object.entries(inicio)) {
      const { input, campo, omitirVacio } = info;
      input.removeAttribute("aria-invalid");
      info.grupo.querySelector(".error-campo")?.remove();
      if (input.disabled) continue;
      if (campo.tipo === "file") {
        if (input.files[0]) archivos[nombre] = input.files[0];
        continue;
      }
      if (omitirVacio && input.value === "") continue;
      if (campo.tipo === "multiple") {
        valores[nombre] = [...input.selectedOptions].map(({ value }) => campo.entero ? Number(value) : value);
      } else if (campo.tipo === "checkbox") {
        valores[nombre] = input.checked;
      } else if (campo.entero && input.value) {
        valores[nombre] = Number(input.value);
      } else {
        valores[nombre] = input.value;
      }
    }
    try {
      const mensaje = await accion(valores, archivos);
      salida.replaceChildren(mensaje ? aviso(mensaje) : "");
    } catch (error) {
      salida.replaceChildren(aviso(error.message, true));
      for (const [campo, mensajes] of Object.entries(error.campos ?? {})) {
        const info = inicio[campo] ?? inicio[campo.split(".").at(-1)];
        if (info) {
          info.input.setAttribute("aria-invalid", "true");
          info.grupo.append(el("small", { class: "error-campo" }, mensajes.join(" ")));
        }
      }
    } finally {
      enviar.disabled = false;
      form.removeAttribute("aria-busy");
    }
  });
  return form;
}

export function tarjetaConvocatoria(conv, acciones = []) {
  return bloque("article", "tarjeta oportunidad",
    el("p", { class: "etiqueta" }, textoEstado(conv.tipo)),
    el("h3", {}, conv.titulo),
    el("p", {}, conv.empresa.nombre, conv.empresa.verificada ? " · Verificada" : ""),
    el("p", { class: "atenuado" }, [conv.ubicacion, textoEstado(conv.modalidad), fecha(conv.fecha_limite)].filter(Boolean).join(" · ")),
    el("p", { class: "metrica-inline" }, "Transparencia " + conv.transparencia_pct + "%"),
    bloque("div", "acciones", [enlace("Ver convocatoria", "#/convocatorias/" + conv.id, "boton secundario"), ...acciones]));
}

export function metricas(datos, titulos) {
  return bloque("div", "metricas", Object.entries(titulos).map(([clave, titulo]) =>
    bloque("div", "tarjeta", el("span", {}, titulo), el("strong", {}, datos[clave] ?? 0))));
}
