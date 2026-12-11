import { decimalLocal, rutaMenu, texto, marca, truth, url, imagen, contiene, repetir, predeterminado, upper, pluralize, date, urlencode, join, slice, timesince } from "./marcado.js";

// partials/_sidebar_por_rol.html
export function v_partials_sidebar_por_rol(s) {
  return `${((local5_rol) => `
  ${(local5_rol === "admin") ? `
    ${v_core_sidebar_admin({...s, rol: local5_rol, seccion: s.seccion})}
  ` : (local5_rol === "reclutador") ? `
    ${v_empresas_sidebar_empresa({...s, rol: local5_rol, seccion: s.seccion})}
  ` : `
    ${v_usuarios_sidebar_egresado({...s, rol: local5_rol, seccion: s.seccion})}
  `}
`)(s.request?.user?.perfil?.rol)}`;
}

// partials/_sidebar_link.html
export function v_partials_sidebar_link(s) {
  return `<a href="${texto(rutaMenu(s.url))}"
   ${(s.key === s.seccion) ? `aria-current="page"` : ``}
   class="group relative flex items-center gap-3 rounded-lg px-3 py-2 transition-colors
          ${(s.key === s.seccion) ? `bg-granate-50 text-granate-700 font-semibold` : `text-slate-600 hover:bg-slate-50 hover:text-slate-900`}">
  ${(s.key === s.seccion) ? `<span class="absolute left-0 top-1.5 bottom-1.5 w-1 rounded-r-full bg-granate-700"></span>` : ``}
  <i data-lucide="${texto(s.icono)}" class="w-4 h-4 shrink-0 ${(s.key !== s.seccion) ? `text-slate-400 group-hover:text-slate-600` : ``}"></i>
  <span class="flex-1">${texto(s.label)}</span>
  ${(truth(s.badge)) ? `<span class="shrink-0 rounded-full bg-granate-600 px-2 py-0.5 text-xs font-semibold text-white">${texto(s.badge)}</span>` : ``}
</a>`;
}

// notificaciones/_campana.html
export function v_notificaciones_campana(s) {
  return `<div class="relative" x-data="{ open: false }" @keydown.escape.window="open = false">
  <button type="button" @click="open = !open" :aria-expanded="open" aria-haspopup="true"
          class="relative inline-flex items-center text-slate-500 hover:text-granate-700" aria-label="Notificaciones">
    <i data-lucide="bell" class="w-5 h-5"></i>
    <span class="sr-only">Notificaciones</span>
    ${(truth(s.notificaciones_no_leidas)) ? `
    <span class="absolute -top-2 -right-2 inline-flex items-center justify-center rounded-full bg-dorado text-granate-900 text-[10px] font-bold h-4 min-w-4 px-1">
      ${texto(s.notificaciones_no_leidas)}
    </span>
    ` : ``}
  </button>

  <div x-cloak x-show="open" @click.outside="open = false"
       x-transition.opacity.duration.150ms
       class="absolute right-0 mt-2 w-80 max-w-[calc(100vw-2rem)] bg-white border border-slate-200 rounded-xl shadow-lg z-50 overflow-hidden">
    <div class="flex items-center justify-between gap-2 px-4 py-3 border-b border-slate-100">
      <span class="text-sm font-semibold text-slate-800">Notificaciones</span>
      ${(truth(s.notificaciones_no_leidas)) ? `
      <form method="post" data-accion="avisos-todos">

        <button class="text-xs text-granate-700 hover:underline">Marcar todas como leídas</button>
      </form>
      ` : ``}
    </div>

    <ul class="max-h-80 overflow-y-auto divide-y divide-slate-100">
      ${repetir(s.notificaciones_recientes, (fila19, j19) => `
      <li class="${(!truth(fila19?.leido)) ? `bg-granate-50/50` : ``}">
        ${(truth(fila19?.url)) ? `
        <a href="${texto(fila19?.url)}" class="flex items-start gap-3 px-4 py-3 hover:bg-slate-50">${v_notificaciones_fila({...s, n: fila19, n: fila19})}</a>
        ` : `
        <div class="flex items-start gap-3 px-4 py-3">${v_notificaciones_fila({...s, n: fila19, n: fila19})}</div>
        `}
      </li>
      `, `
      <li class="px-4 py-8 text-center text-sm text-slate-400">
        <i data-lucide="bell-off" class="w-5 h-5 mx-auto mb-1.5"></i>
        Sin notificaciones
      </li>
      `)}
    </ul>

    <a href="${texto(url({...s}, "notificaciones:lista"))}"
       class="block px-4 py-2.5 text-center text-sm font-medium text-granate-700 hover:bg-slate-50 border-t border-slate-100">
      Ver todas
    </a>
  </div>
</div>`;
}

// notificaciones/_fila.html
export function v_notificaciones_fila(s) {
  return `<span class="shrink-0 mt-0.5 h-9 w-9 rounded-full grid place-items-center
  ${(s.n?.tipo === "observada") ? `bg-alerta/10 text-alerta
  ` : (s.n?.tipo === "nueva_pertinente") ? `bg-exito/10 text-exito
  ` : (s.n?.tipo === "fecha_limite") ? `bg-peligro/10 text-peligro
  ` : `bg-granate-50 text-granate-700`}">
  ${(s.n?.tipo === "observada") ? `<i data-lucide="wrench" class="w-4 h-4"></i>
  ` : (s.n?.tipo === "nueva_pertinente") ? `<i data-lucide="sparkles" class="w-4 h-4"></i>
  ` : (s.n?.tipo === "fecha_limite") ? `<i data-lucide="calendar-clock" class="w-4 h-4"></i>
  ` : (s.n?.tipo === "resumen") ? `<i data-lucide="mail" class="w-4 h-4"></i>
  ` : `<i data-lucide="bell" class="w-4 h-4"></i>`}
</span>
<span class="min-w-0 flex-1">
  <span class="block text-sm text-slate-700 ${(!truth(s.n?.leido)) ? `font-medium` : ``}">${texto(s.n?.mensaje)}</span>
  <span class="block text-xs text-slate-400 mt-0.5">hace ${texto(timesince(s.n?.creado_en))}</span>
</span>
${(!truth(s.n?.leido)) ? `<span class="shrink-0 mt-1.5 h-2 w-2 rounded-full bg-granate-600" title="No leída"></span>` : ``}`;
}

// usuarios/_sidebar_egresado.html
export function v_usuarios_sidebar_egresado(s) {
  return `${v_partials_sidebar_link({...s, url: "/usuarios/dashboard/", icono: "layout-dashboard", label: "Panel", key: "dashboard", seccion: s.seccion})}
${v_partials_sidebar_link({...s, url: "/usuarios/perfil/", icono: "user", label: "Mi perfil", key: "perfil", seccion: s.seccion})}
${v_partials_sidebar_link({...s, url: "/usuarios/guardadas/", icono: "bookmark", label: "Guardadas", key: "guardadas", seccion: s.seccion})}
${v_partials_sidebar_link({...s, url: "/usuarios/historial/", icono: "history", label: "Historial", key: "historial", seccion: s.seccion})}
${v_partials_sidebar_link({...s, url: "/notificaciones/", icono: "bell", label: "Notificaciones", key: "notificaciones", seccion: s.seccion})}
${v_partials_sidebar_link({...s, url: "/notificaciones/institucionales/", icono: "megaphone", label: "Mensajes", key: "mensajes", seccion: s.seccion, badge: s.mensajes_no_leidos})}
${v_partials_sidebar_link({...s, url: "/usuarios/ayuda/", icono: "circle-help", label: "Ayuda", key: "ayuda", seccion: s.seccion})}`;
}

// empresas/_sidebar_empresa.html
export function v_empresas_sidebar_empresa(s) {
  return `${v_partials_sidebar_link({...s, url_guia: url({...s}, "core:como_funciona"), url: "/empresas/dashboard/", icono: "layout-dashboard", label: "Inicio", key: "dashboard", seccion: s.seccion})}
${s.puede_publicar === false ?
  `<span aria-disabled="true" class="flex items-center gap-3 rounded-lg px-3 py-2 text-slate-400">
    <i data-lucide="plus-circle" class="h-4 w-4"></i> Publicar convocatoria
  </span>` :
  v_partials_sidebar_link({...s, url: "/empresas/publicar/", icono: "plus-circle", label: "Publicar convocatoria", key: "publicar", seccion: s.seccion})}
${v_partials_sidebar_link({...s, url_guia: url({...s}, "core:como_funciona"), url: "/empresas/perfil/", icono: "building-2", label: "Perfil de empresa", key: "perfil", seccion: s.seccion})}
${v_partials_sidebar_link({...s, url_guia: url({...s}, "core:como_funciona"), url: "/notificaciones/", icono: "bell", label: "Notificaciones", key: "notificaciones", seccion: s.seccion})}
${v_partials_sidebar_link({...s, url_guia: url({...s}, "core:como_funciona"), url: url({...s}, "core:como_funciona"), icono: "book-open", label: "Guía y plantillas", key: "guia", seccion: s.seccion})}`;
}

// core/_sidebar_admin.html
export function v_core_sidebar_admin(s) {
  return `${v_partials_sidebar_link({...s, url: "/panel-admin/", icono: "inbox", label: "Bandeja", key: "panel", seccion: s.seccion})}
${v_partials_sidebar_link({...s, url: "/notificaciones/", icono: "bell", label: "Notificaciones", key: "notificaciones", seccion: s.seccion})}
${v_partials_sidebar_link({...s, url: "/admin/", icono: "settings", label: "Django Admin", key: "django", seccion: s.seccion})}`;
}

// core/_alerta_badge.html
export function v_core_alerta_badge(s) {
  return `${(s.tipo === "duplicado") ? `
<span class="inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-xs font-medium bg-peligro/10 text-peligro">
  <i data-lucide="copy" class="w-3.5 h-3.5"></i>Duplicado${(truth(s.sim)) ? ` ${texto(Math.round((s.sim) / (1) * (100)))}%` : ``}
</span>
` : (s.tipo === "incompleta") ? `
<span class="inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-xs font-medium bg-alerta/10 text-alerta">
  <i data-lucide="file-warning" class="w-3.5 h-3.5"></i>Incompleta
</span>
` : (s.tipo === "baja_transparencia") ? `
<span class="inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-xs font-medium bg-alerta/10 text-alerta">
  <i data-lucide="eye-off" class="w-3.5 h-3.5"></i>Baja transparencia
</span>
` : (s.tipo === "exceso_difusion") ? `
<span class="inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-xs font-medium bg-dorado/15 text-dorado">
  <i data-lucide="megaphone" class="w-3.5 h-3.5"></i>Exceso de difusión
</span>
` : ``}`;
}

// core/_chip_filtro.html
export function v_core_chip_filtro(s) {
  return `<a href="${texto(s.ruta_filtros)}?filtro=${texto(s.key)}${(truth(s.q)) ? `&q=${texto(urlencode(s.q))}` : ``}${((truth(s.orden)) && (s.orden !== "antiguedad")) ? `&orden=${texto(s.orden)}` : ``}"
   ${(s.filtro === s.key) ? `aria-current="true"` : ``}
   class="inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-sm font-medium transition
          ${(s.filtro === s.key) ? `bg-granate-700 text-white` : `text-slate-600 hover:bg-slate-100 hover:text-granate-700`}">
  ${texto(s.label)}
  <span class="rounded-full px-1.5 text-xs tabular-nums ${(s.filtro === s.key) ? `bg-white/20 text-white` : `bg-slate-100 text-slate-500`}">${texto(s.n)}</span>
</a>`;
}

// core/_dato.html
export function v_core_dato(s) {
  return `<div>
  <dt class="text-xs uppercase tracking-wide text-slate-400">${texto(s.label)}</dt>
  <dd class="mt-0.5 text-sm text-slate-700">${texto(predeterminado(s.valor, "—"))}</dd>
</div>`;
}

// core/_beneficio.html
export function v_core_beneficio(s) {
  return `<div class="flex items-start gap-4">
  <span class="shrink-0 h-11 w-11 rounded-full bg-granate-100 text-granate-700 flex items-center justify-center">
    <i data-lucide="${texto(s.icono)}" class="w-5 h-5"></i>
  </span>
  <div>
    <h3 class="font-semibold text-slate-800">${texto(s.titulo)}</h3>
    <p class="text-sm text-slate-500">${texto(s.texto)}</p>
  </div>
</div>`;
}

// core/_valor.html
export function v_core_valor(s) {
  return `<div>
  <div class="h-10 w-10 rounded-full bg-granate-100 text-granate-700 flex items-center justify-center">
    <i data-lucide="${texto(s.icono)}" class="w-5 h-5"></i>
  </div>
  <h3 class="mt-3 font-semibold text-slate-800 text-sm">${texto(s.titulo)}</h3>
  <p class="mt-1 text-sm text-slate-500">${texto(s.texto)}</p>
</div>`;
}

// core/_valor_granate.html
export function v_core_valor_granate(s) {
  return `<div class="flex items-start gap-3">
  <span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-white/10 text-white">
    <i data-lucide="${texto(s.icono)}" class="w-5 h-5"></i>
  </span>
  <div>
    <dt class="font-semibold text-white">${texto(s.titulo)}</dt>
    <dd class="mt-0.5 text-sm text-white/75">${texto(s.texto)}</dd>
  </div>
</div>`;
}

// usuarios/_valor_login.html
export function v_usuarios_valor_login(s) {
  return `<li class="flex items-start gap-3">
  <span class="shrink-0 h-9 w-9 rounded-full bg-white/15 flex items-center justify-center">
    <i data-lucide="${texto(s.icono)}" class="w-5 h-5"></i>
  </span>
  <div>
    <p class="font-semibold">${texto(s.titulo)}</p>
    <p class="text-sm text-white/70">${texto(s.texto)}</p>
  </div>
</li>`;
}

// convocatorias/_transparencia.html
export function v_convocatorias_transparencia(s) {
  return `${(s.variant === "bar") ? `
<div class="flex items-center gap-2 min-w-[7rem]" role="img" aria-label="Transparencia ${texto(s.et)}, ${texto(s.pct)} por ciento">
  <div class="h-1.5 flex-1 rounded-full bg-slate-100 overflow-hidden">
    <div class="h-full rounded-full ${(s.et === "alta") ? `bg-exito` : (s.et === "media") ? `bg-alerta` : `bg-peligro`}" style="width: ${texto(s.pct)}%"></div>
  </div>
  <span class="text-xs font-semibold tabular-nums ${(s.et === "alta") ? `text-exito` : (s.et === "media") ? `text-alerta` : `text-peligro`}">${texto(s.pct)}%</span>
</div>
` : (s.variant === "dot") ? `
<span class="h-1.5 w-1.5 rounded-full ${(s.et === "alta") ? `bg-exito` : (s.et === "media") ? `bg-alerta` : `bg-peligro`}"
      role="img" aria-label="Transparencia ${texto(s.et)}, ${texto(s.pct)} por ciento"></span>
` : `
<span title="Transparencia ${texto(s.pct)}%" aria-label="Transparencia ${texto(s.et)}, ${texto(s.pct)} por ciento"
      class="shrink-0 inline-flex items-center gap-1.5 text-xs font-medium rounded-full px-2.5 py-1
      ${(s.et === "alta") ? `bg-exito/10 text-exito` : (s.et === "media") ? `bg-alerta/10 text-alerta` : `bg-peligro/10 text-peligro`}">
  <span class="h-2 w-2 rounded-full ${(s.et === "alta") ? `bg-exito` : (s.et === "media") ? `bg-alerta` : `bg-peligro`}"></span>
  ${texto(s.pct)}%
</span>
`}`;
}

// convocatorias/_tarjeta.html
export function v_convocatorias_tarjeta(s) {
  return `<article id="conv-${texto(s.conv?.id)}" class="scroll-mt-20 rounded-xl border border-slate-200 bg-white p-5 hover:shadow-sm hover:border-granate-200 transition">
  <div class="flex items-start justify-between gap-3">
    <div class="flex items-start gap-3 min-w-0">
      ${(truth(s.conv?.empresa?.logo_src)) ? `
      <img src="${texto(imagen(s.conv?.empresa?.logo_src))}" alt="" class="h-14 w-14 shrink-0 rounded-lg object-cover border border-slate-200">
      ` : ``}
      <div class="min-w-0">
        <a href="${texto(url({...s}, "convocatorias:detalle", s.conv?.id))}" class="font-semibold text-granate-700 hover:underline">
          ${texto(s.conv?.titulo)}
        </a>
        <p class="text-sm text-slate-500 truncate">
          ${texto(s.conv?.empresa)}
          ${(truth(s.conv?.empresa?.verificada)) ? `<i data-lucide="badge-check" class="inline w-3.5 h-3.5 text-exito align-text-bottom" title="Empresa verificada"></i>` : ``}
        </p>
      </div>
    </div>
    ${v_convocatorias_transparencia({...s, et: s.conv?.etiqueta_transparencia, pct: s.conv?.transparencia_pct, variant: "pill"})}
  </div>

  <!-- Meta -->
  <div class="mt-3 flex flex-wrap gap-2 text-xs">
    <span class="rounded-full bg-granate-50 text-granate-700 px-2 py-0.5">${texto(s.conv?.get_tipo_display)}</span>
    ${(truth(s.conv?.modalidad)) ? `<span class="rounded-full bg-slate-100 text-slate-600 px-2 py-0.5">${texto(s.conv?.get_modalidad_display)}</span>` : ``}
    ${(truth(s.conv?.ubicacion)) ? `<span class="inline-flex items-center gap-1 text-slate-500"><i data-lucide="map-pin" class="w-3.5 h-3.5"></i>${texto(s.conv?.ubicacion)}</span>` : ``}
  </div>

  <!-- Sueldo + fecha límite (datos decisivos) -->
  <div class="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-sm">
    ${((truth(s.conv?.banda_salarial_min)) && (truth(s.conv?.banda_salarial_max)) && (!truth(s.conv?.salario_confidencial))) ? `
      <span class="inline-flex items-center gap-1.5 font-medium text-slate-700">
        <i data-lucide="wallet" class="w-4 h-4 text-granate-700"></i> S/ ${texto(decimalLocal(s.conv?.banda_salarial_min))} – ${texto(decimalLocal(s.conv?.banda_salarial_max))}
      </span>
    ` : (truth(s.conv?.salario_confidencial)) ? `
      <span class="text-slate-500 text-xs">Salario confidencial</span>
    ` : ``}
    ${(truth(s.conv?.fecha_limite)) ? `
      <span class="inline-flex items-center gap-1.5 ${(truth(s.conv?.cierra_pronto)) ? `text-peligro font-medium` : `text-slate-500`}"
            title="Postula hasta ${texto(date(s.conv?.fecha_limite, "j M Y"))}">
        <i data-lucide="calendar-clock" class="w-4 h-4"></i>
        ${((local59_d) => `
          ${(local59_d === 0) ? `Cierra hoy` : (local59_d === 1) ? `Cierra mañana` : (local59_d > 1) ? `Cierra en ${texto(local59_d)} días` : `Cerrada`}
        `)(s.conv?.dias_para_cierre)}
      </span>
    ` : ``}
  </div>

  ${(truth(s.motivos)) ? `
  <p class="mt-3 inline-flex items-start gap-1.5 text-xs text-granate-700 bg-granate-50 rounded-lg px-3 py-2">
    <i data-lucide="sparkles" class="w-3.5 h-3.5 mt-0.5 shrink-0"></i>
    <span>Recomendado: ${texto(join(s.motivos, " · "))}</span>
  </p>
  ` : ``}

  <!-- Acciones -->
  <div class="mt-4 flex items-center gap-2">
    <a href="${texto(url({...s}, "convocatorias:detalle", s.conv?.id))}"
       class="inline-flex items-center gap-1.5 rounded-lg bg-granate-700 px-3.5 py-1.5 text-sm font-medium text-white hover:bg-granate-800">
      Ver detalle <i data-lucide="arrow-right" class="w-3.5 h-3.5"></i>
    </a>
    <form method="post" data-accion="guardar-convocatoria-usuario" data-id="${texto(s.conv?.id)}">

      <input type="hidden" name="next" value="${texto(s.request?.get_full_path)}#conv-${texto(s.conv?.id)}">
      ${(contiene(s.guardadas_ids, s.conv?.id)) ? `
      <button class="inline-flex items-center gap-1.5 rounded-lg border border-granate-700 px-3.5 py-1.5 text-sm font-medium text-granate-700 hover:bg-granate-50" title="Quitar de guardadas">
        <i data-lucide="bookmark-check" class="w-4 h-4"></i> Guardada
      </button>
      ` : `
      <button class="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 px-3.5 py-1.5 text-sm font-medium text-slate-600 hover:bg-slate-50" title="Guardar">
        <i data-lucide="bookmark" class="w-4 h-4"></i> Guardar
      </button>
      `}
    </form>
  </div>
</article>`;
}

// convocatorias/_oportunidad.html
export function v_convocatorias_oportunidad(s) {
  return `${((local5_conv) => `
<article id="conv-${texto(local5_conv?.id)}"
         class="scroll-mt-24 flex flex-col rounded-2xl border border-slate-200 bg-white p-5 shadow-sm hover:shadow-md hover:border-granate-200 transition">
  <!-- Encabezado -->
  <div class="flex items-start gap-3">
    ${(truth(local5_conv?.empresa?.logo_src)) ? `
    <img src="${texto(imagen(local5_conv?.empresa?.logo_src))}" alt="" class="h-12 w-12 shrink-0 rounded-xl object-cover border border-slate-200">
    ` : `
    <span class="h-12 w-12 shrink-0 rounded-xl bg-granate-50 text-granate-700 grid place-items-center font-bold">
      ${texto(upper(slice(predeterminado(local5_conv?.empresa?.nombre_comercial, local5_conv?.empresa?.razon_social), ":1")))}
    </span>
    `}
    <div class="min-w-0 flex-1">
      <a href="${texto(url({...s, conv: local5_conv}, "convocatorias:detalle", local5_conv?.id))}" class="block font-semibold text-slate-800 hover:text-granate-700 leading-snug">
        ${texto(local5_conv?.titulo)}
      </a>
      <p class="text-sm text-slate-500 truncate">
        ${texto(local5_conv?.empresa)}
        ${(truth(local5_conv?.empresa?.verificada)) ? `<i data-lucide="badge-check" class="inline w-3.5 h-3.5 text-exito align-text-bottom" title="Empresa verificada"></i>` : ``}
      </p>
    </div>
    ${v_convocatorias_transparencia({...s, conv: local5_conv, et: local5_conv?.etiqueta_transparencia, pct: local5_conv?.transparencia_pct, variant: "pill"})}
  </div>

  <!-- Compatibilidad (Match) -->
  <div class="mt-4">
    <div class="flex items-center justify-between text-xs">
      <span class="font-semibold ${(s.item?.match >= 80) ? `text-exito` : (s.item?.match >= 60) ? `text-granate-700` : `text-slate-500`}">
        ${texto(s.item?.match)}% compatible
      </span>
    </div>
    <div class="mt-1 h-2 rounded-full bg-slate-100 overflow-hidden"
         role="img" aria-label="Compatibilidad ${texto(s.item?.match)} por ciento">
      <div class="h-full rounded-full ${(s.item?.match >= 80) ? `bg-exito` : (s.item?.match >= 60) ? `bg-granate-600` : `bg-slate-400`}"
           style="width: ${texto(s.item?.match)}%"></div>
    </div>
  </div>

  <!-- Meta clave -->
  <div class="mt-4 grid grid-cols-2 gap-x-4 gap-y-2 text-sm">
    <span class="inline-flex items-center gap-1.5 text-slate-600"><i data-lucide="briefcase" class="w-4 h-4 text-slate-400"></i>${texto(local5_conv?.get_tipo_display)}</span>
    ${(truth(local5_conv?.modalidad)) ? `<span class="inline-flex items-center gap-1.5 text-slate-600"><i data-lucide="monitor" class="w-4 h-4 text-slate-400"></i>${texto(local5_conv?.get_modalidad_display)}</span>` : ``}
    ${(truth(local5_conv?.ubicacion)) ? `<span class="inline-flex items-center gap-1.5 text-slate-600"><i data-lucide="map-pin" class="w-4 h-4 text-slate-400"></i>${texto(local5_conv?.ubicacion)}</span>` : ``}
    ${((truth(local5_conv?.banda_salarial_min)) && (truth(local5_conv?.banda_salarial_max)) && (!truth(local5_conv?.salario_confidencial))) ? `
      <span class="inline-flex items-center gap-1.5 font-medium text-slate-700"><i data-lucide="wallet" class="w-4 h-4 text-granate-700"></i>S/ ${texto(decimalLocal(local5_conv?.banda_salarial_min))}–${texto(decimalLocal(local5_conv?.banda_salarial_max))}</span>
    ` : (truth(local5_conv?.salario_confidencial)) ? `
      <span class="inline-flex items-center gap-1.5 text-slate-500"><i data-lucide="wallet" class="w-4 h-4 text-slate-400"></i>Confidencial</span>
    ` : ``}
    ${(truth(local5_conv?.fecha_limite)) ? `
      <span class="inline-flex items-center gap-1.5 ${(truth(local5_conv?.cierra_pronto)) ? `text-peligro font-medium` : `text-slate-600`}"
            title="Postula hasta ${texto(date(local5_conv?.fecha_limite, "j M Y"))}">
        <i data-lucide="calendar-clock" class="w-4 h-4 ${(!truth(local5_conv?.cierra_pronto)) ? `text-slate-400` : ``}"></i>
        ${((local91_d) => `${(local91_d === 0) ? `Cierra hoy` : (local91_d === 1) ? `Cierra mañana` : (local91_d > 1) ? `Cierra en ${texto(local91_d)} días` : `Cerrada`}`)(local5_conv?.dias_para_cierre)}
      </span>
    ` : ``}
  </div>

  <!-- ¿Por qué te recomendamos? -->
  ${(truth(s.item?.chips)) ? `
  <div class="mt-4 rounded-xl bg-granate-50/60 p-3">
    <p class="text-xs font-medium text-granate-700 flex items-center gap-1.5"><i data-lucide="sparkles" class="w-3.5 h-3.5"></i> ¿Por qué te la recomendamos?</p>
    <div class="mt-2 flex flex-wrap gap-1.5">
      ${repetir(s.item?.chips, (fila109, j109) => `
      <span class="rounded-full bg-white border border-granate-100 text-granate-700 text-xs px-2.5 py-1">${texto(fila109)}</span>
      `)}
    </div>
  </div>
  ` : ``}

  <!-- Acciones -->
  <div class="mt-5 flex items-center gap-3">
    <a href="${texto(url({...s, conv: local5_conv}, "convocatorias:detalle", local5_conv?.id))}"
       class="flex-1 inline-flex items-center justify-center gap-2 rounded-xl bg-granate-700 px-4 py-2.5 text-sm font-semibold text-white hover:bg-granate-800">
      Ver oportunidad <i data-lucide="arrow-right" class="w-4 h-4"></i>
    </a>
    <form method="post" data-accion="guardar-convocatoria-usuario" data-id="${texto(local5_conv?.id)}">

      <input type="hidden" name="next" value="${texto(s.request?.get_full_path)}#conv-${texto(local5_conv?.id)}">
      ${(contiene(s.guardadas_ids, local5_conv?.id)) ? `
      <button aria-label="Quitar de guardadas" title="Guardada"
              class="inline-flex items-center justify-center h-10 w-10 rounded-xl border border-granate-700 text-granate-700 hover:bg-granate-50">
        <i data-lucide="heart" class="w-5 h-5 fill-current"></i>
      </button>
      ` : `
      <button aria-label="Guardar oportunidad" title="Guardar"
              class="inline-flex items-center justify-center h-10 w-10 rounded-xl border border-slate-300 text-slate-500 hover:border-granate-300 hover:text-granate-700">
        <i data-lucide="heart" class="w-5 h-5"></i>
      </button>
      `}
    </form>
  </div>
</article>
`)(s.item?.conv)}`;
}

// convocatorias/_tri_estado.html
export function v_convocatorias_tri_estado(s) {
  return `<div class="campo" x-data="{ v: '${(s.field?.value === true) ? `true` : (s.field?.value === false) ? `false` : ``}' }">
  <span class="font-medium">${texto(s.field?.label)}</span>
  <input type="hidden" name="${texto(s.field?.html_name)}" :value="v">
  <fieldset class="seg-tri">
    <legend class="sr-only">${texto(s.field?.label)}</legend>
    <button type="button" @click="v='true'" :aria-pressed="v==='true'" :class="{ 'seg-on': v==='true' }">
      <i data-lucide="check" class="w-3.5 h-3.5"></i> Sí
    </button>
    <button type="button" @click="v='false'" :aria-pressed="v==='false'" :class="{ 'seg-on': v==='false' }">
      <i data-lucide="x" class="w-3.5 h-3.5"></i> No
    </button>
    <button type="button" @click="v=''" :aria-pressed="v===''" :class="{ 'seg-on': v==='' }">
      No especificar
    </button>
  </fieldset>
  ${marca(s.field?.errors)}
</div>`;
}

// empresas/_delta.html
export function v_empresas_delta(s) {
  return `${(s.delta !== null) ? `
<span class="inline-flex items-center gap-0.5 text-xs font-medium
  ${(s.delta > 0) ? `text-exito` : (s.delta < 0) ? `text-peligro` : `text-slate-400`}"
  title="Variación respecto a los 7 días previos">
  <i data-lucide="${(s.delta > 0) ? `trending-up` : (s.delta < 0) ? `trending-down` : `minus`}" class="w-3 h-3"></i>
  ${(s.delta > 0) ? `+` : ``}${texto(s.delta)}%
</span>
` : `
<span class="text-xs text-slate-300">7 días</span>
`}`;
}

// empresas/_estado_badge.html
export function v_empresas_estado_badge(s) {
  return `<span class="inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium
  ${(s.estado === "publicada") ? `bg-exito/10 text-exito
  ` : (s.estado === "pendiente") ? `bg-info/10 text-info
  ` : (s.estado === "observada") ? `bg-alerta/10 text-alerta
  ` : (s.estado === "rechazada") ? `bg-peligro/10 text-peligro
  ` : (s.estado === "caducada") ? `bg-slate-100 text-slate-500
  ` : `bg-slate-100 text-slate-600`}">
  <span class="h-1.5 w-1.5 rounded-full
    ${(s.estado === "publicada") ? `bg-exito
    ` : (s.estado === "pendiente") ? `bg-info
    ` : (s.estado === "observada") ? `bg-alerta
    ` : (s.estado === "rechazada") ? `bg-peligro
    ` : (s.estado === "caducada") ? `bg-slate-400
    ` : `bg-slate-400`}"></span>
  ${texto(s.label)}
</span>`;
}

// empresas/_fecha_limite.html
export function v_empresas_fecha_limite(s) {
  return `${(s.dias === null) ? `
<span class="text-slate-400">Sin fecha</span>
` : (s.dias < 0) ? `
<span class="inline-flex items-center gap-1 text-peligro font-medium"><i data-lucide="calendar-x" class="w-3.5 h-3.5"></i> Vencida</span>
` : (s.dias === 0) ? `
<span class="inline-flex items-center gap-1 text-peligro font-medium"><i data-lucide="alarm-clock" class="w-3.5 h-3.5"></i> Vence hoy</span>
` : (s.dias <= 3) ? `
<span class="inline-flex items-center gap-1 text-alerta font-medium"><i data-lucide="alarm-clock" class="w-3.5 h-3.5"></i> Vence en ${texto(s.dias)} día${texto(pluralize(s.dias))}</span>
` : `
<span class="inline-flex items-center gap-1 text-slate-600"><i data-lucide="calendar" class="w-3.5 h-3.5"></i> ${texto(date(s.fecha, "j \\d\\e F \\d\\e Y"))}</span>
`}`;
}

// convocatorias/_panel_transparencia.html
export function v_convocatorias_panel_transparencia() {
  return `<aside class="lg:sticky lg:top-20">
  <div data-transparencia class="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm">
    <div class="flex items-end justify-between gap-3">
      <div>
        <p class="text-sm font-semibold text-slate-700">Transparencia</p>
        <p class="text-xs text-slate-500 mt-0.5">Se calcula en vivo.</p>
      </div>
      <span class="text-3xl font-extrabold tabular-nums leading-none" data-puntaje
            :class="colores.texto" x-text="evaluacion ? evaluacion.transparencia_pct + '%' : '—'"></span>
    </div>

    <div class="mt-3 h-2.5 rounded-full bg-slate-200/80 overflow-hidden">
      <div class="h-full rounded-full transition-all duration-500 ease-out"
           :class="colores.fondo" :style="'width: ' + (evaluacion?.transparencia_pct ?? 0) + '%'"></div>
    </div>
    <p class="mt-2 text-xs font-medium" :class="colores.texto"
       x-text="colores.nivel ?? ''"></p>
    <p class="mt-2 text-xs text-peligro" role="status" x-show="error" x-cloak x-text="error"></p>
    <ul class="mt-4 space-y-2 border-t border-slate-100 pt-4">
      <template x-for="item in evaluacion?.desglose_transparencia ?? []" :key="item.criterio">
        <li class="flex items-center gap-2.5 text-sm">
          <span class="grid h-5 w-5 shrink-0 place-items-center rounded-full text-[11px] font-bold transition-colors"
                :class="item.presente ? 'bg-exito text-white' : 'bg-slate-200 text-slate-200'">✓</span>
          <span class="flex-1 leading-snug"
                :class="item.presente ? 'text-slate-400 line-through decoration-slate-300' : 'text-slate-700'"
                x-text="item.etiqueta"></span>
          <span class="shrink-0 text-xs font-semibold tabular-nums"
                :class="item.presente ? 'text-exito' : 'text-slate-400'"
                x-text="(item.presente ? '' : '+') + item.puntos + '%'"></span>
        </li>
      </template>
    </ul>
    <p class="mt-4 flex items-start gap-2 rounded-xl bg-granate-50/70 p-3 text-xs text-granate-800" x-show="proximo" x-cloak>
      <i data-lucide="arrow-up-circle" class="w-4 h-4 shrink-0 mt-0.5"></i><span x-text="proximo"></span>
    </p>
    <p class="mt-4 flex items-center gap-2 rounded-xl bg-exito/10 p-3 text-xs font-medium text-exito"
       x-show="evaluacion && !proximo" x-cloak>
      <i data-lucide="check-circle-2" class="w-4 h-4 shrink-0"></i> ¡Cumples todos los factores!
    </p>
  </div>
</aside>`;
}
