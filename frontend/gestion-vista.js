import { decimalLocal, texto, truth, url, contiene, repetir, predeterminado, pluralize, date, urlencode, join, length, add } from "./marcado.js";
import { v_core_chip_filtro, v_core_alerta_badge, v_empresas_estado_badge, v_core_dato, v_convocatorias_transparencia } from "./componentes-vista.js";

// core/panel_admin.html · topbar_actions
export function v_core_panel_admin_topbar_actions(s) {
  return `<a href="/admin/"
     class="hidden sm:inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-3 py-1.5 text-sm font-medium text-slate-600 hover:border-granate-300 hover:text-granate-700">
    <i data-lucide="settings" class="w-4 h-4"></i> Configuración
  </a>`;
}

// core/panel_admin.html · dashboard_content
export function v_core_panel_admin_dashboard_content(s) {
  return `<div class="max-w-6xl space-y-6">

  <!-- ===== Métricas: dos grupos ===== -->
  <div class="grid gap-4 lg:grid-cols-2">

    <!-- Cola de trabajo (clicables: filtran la bandeja) -->
    <section class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 class="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
        <i data-lucide="inbox" class="w-4 h-4 text-granate-700"></i> Cola de trabajo
      </h2>
      <div class="mt-4 grid grid-cols-3 divide-x divide-slate-100">
        <a href="${texto(s.ruta_filtros)}?filtro=todas" class="group px-1 first:pl-0 rounded-lg focus:outline-none focus:ring-2 focus:ring-granate-200"
           aria-label="Ver todas las ${texto(s.metricas?.recibidas)} convocatorias recibidas">
          <p class="text-2xl font-bold leading-none text-slate-800 group-hover:text-granate-700">${texto(s.metricas?.recibidas)}</p>
          <p class="mt-1.5 text-xs text-slate-500 group-hover:text-granate-700">Recibidas</p>
        </a>
        <a href="${texto(s.ruta_filtros)}?filtro=pendiente" class="group px-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-granate-200"
           aria-label="Filtrar ${texto(s.metricas?.pendientes)} pendientes">
          <p class="text-2xl font-bold leading-none ${(truth(s.metricas?.pendientes)) ? `text-alerta` : `text-slate-800`}">${texto(s.metricas?.pendientes)}</p>
          <p class="mt-1.5 text-xs text-slate-500 group-hover:text-granate-700">Pendientes</p>
        </a>
        <a href="${texto(s.ruta_filtros)}?filtro=duplicado" class="group px-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-granate-200"
           aria-label="Filtrar ${texto(s.metricas?.duplicados)} con posible duplicado">
          <p class="text-2xl font-bold leading-none ${(truth(s.metricas?.duplicados)) ? `text-peligro` : `text-slate-800`}">${texto(s.metricas?.duplicados)}</p>
          <p class="mt-1.5 text-xs text-slate-500 group-hover:text-granate-700">Con duplicado</p>
        </a>
      </div>
    </section>

    <!-- Salud del sistema -->
    <section class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 class="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
        <i data-lucide="activity" class="w-4 h-4 text-granate-700"></i> Salud del sistema
      </h2>
      <div class="mt-4 flex items-center gap-5">
        <div class="shrink-0">
          <p class="text-2xl font-bold leading-none text-exito">${texto(s.metricas?.validadas)}</p>
          <p class="mt-1.5 text-xs text-slate-500">Publicadas</p>
        </div>
        <div class="h-10 w-px bg-slate-200"></div>
        <div class="min-w-0 flex-1">
          <div class="flex items-center justify-between text-xs">
            <span class="text-slate-500">Índice de transparencia</span>
            <span class="font-semibold tabular-nums ${(s.metricas?.indice_transparencia >= 80) ? `text-exito` : (s.metricas?.indice_transparencia >= 50) ? `text-alerta` : `text-peligro`}">${texto(s.metricas?.indice_transparencia)}%</span>
          </div>
          <div class="mt-1.5 h-2 rounded-full bg-slate-100 overflow-hidden"
               role="img" aria-label="Índice de transparencia general ${texto(s.metricas?.indice_transparencia)} por ciento">
            <div class="h-full rounded-full ${(s.metricas?.indice_transparencia >= 80) ? `bg-exito` : (s.metricas?.indice_transparencia >= 50) ? `bg-alerta` : `bg-peligro`}" style="width: ${texto(s.metricas?.indice_transparencia)}%"></div>
          </div>
          <p class="mt-1.5 text-xs text-slate-500">Promedio de las convocatorias publicadas</p>
        </div>
      </div>
    </section>
  </div>

  <!-- ===== Bandeja (foco) ===== -->
  <section class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">

    <!-- Cabecera: título + buscador -->
    <div class="flex flex-wrap items-center gap-3 p-4 sm:p-5 border-b border-slate-100">
      <h2 class="flex items-center gap-2 font-semibold text-slate-800">
        <i data-lucide="list-checks" class="w-4 h-4 text-granate-700"></i> Cola priorizada
        <span class="text-xs font-normal text-slate-400">más antiguas primero</span>
      </h2>
      <form data-accion="filtro-admin" method="get" class="relative ml-auto">
        ${((truth(s.filtro)) && (s.filtro !== "todas")) ? `<input type="hidden" name="filtro" value="${texto(s.filtro)}">` : ``}
        ${((truth(s.orden)) && (s.orden !== "antiguedad")) ? `<input type="hidden" name="orden" value="${texto(s.orden)}">` : ``}
        <label for="q" class="sr-only">Buscar convocatoria por título o empresa</label>
        <i data-lucide="search" class="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"></i>
        <input type="search" name="q" id="q" value="${texto(s.q)}" placeholder="Buscar por título o empresa…"
               class="w-48 focus:w-64 transition-all pl-9 pr-3 py-1.5 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-granate-200 focus:border-granate-400">
      </form>
    </div>

    <!-- Chips de filtro + orden -->
    <div class="flex flex-wrap items-center gap-2 px-4 sm:px-5 pt-4">
      <div class="flex flex-wrap items-center gap-1">
        ${v_core_chip_filtro({...s, key: "todas", label: "Todas", n: s.conteos?.todas, filtro: s.filtro, q: s.q, orden: s.orden})}
        ${v_core_chip_filtro({...s, key: "pendiente", label: "Pendientes", n: s.conteos?.pendiente, filtro: s.filtro, q: s.q, orden: s.orden})}
        ${v_core_chip_filtro({...s, key: "observada", label: "Observadas", n: s.conteos?.observada, filtro: s.filtro, q: s.q, orden: s.orden})}
        ${v_core_chip_filtro({...s, key: "duplicado", label: "Con duplicado", n: s.conteos?.duplicado, filtro: s.filtro, q: s.q, orden: s.orden})}
        ${v_core_chip_filtro({...s, key: "limpias", label: "Sin alertas", n: s.conteos?.limpias, filtro: s.filtro, q: s.q, orden: s.orden})}
      </div>
      <div class="ml-auto flex items-center gap-1 text-xs text-slate-500">
        <span class="hidden sm:inline">Orden:</span>
        <a href="${texto(s.ruta_filtros)}?filtro=${texto(s.filtro)}${(truth(s.q)) ? `&q=${texto(urlencode(s.q))}` : ``}" class="rounded-md px-2 py-1 ${(s.orden === "antiguedad") ? `bg-slate-100 font-semibold text-slate-700` : `hover:text-granate-700`}">Antigüedad</a>
        <a href="${texto(s.ruta_filtros)}?filtro=${texto(s.filtro)}${(truth(s.q)) ? `&q=${texto(urlencode(s.q))}` : ``}&orden=riesgo" class="rounded-md px-2 py-1 ${(s.orden === "riesgo") ? `bg-slate-100 font-semibold text-slate-700` : `hover:text-granate-700`}">Riesgo</a>
      </div>
    </div>

    <!-- Form de aprobación en lote (vacío; los checkboxes lo referencian con form="bulk") -->
    <form id="bulk" method="post" data-accion="aprobar-lote">

      <input type="hidden" name="next" value="${texto(s.request?.get_full_path)}">
    </form>

    <div class="mt-3" data-limpias="${texto(s.ids_limpias)}" x-data="{ sel: [], allClean: JSON.parse($el.dataset.limpias) }">

      <!-- Barra de selección -->
      <div class="flex items-center justify-between gap-3 px-4 sm:px-5 py-2 border-y border-slate-100 text-sm">
        <label class="inline-flex items-center gap-2 text-slate-500 ${(!truth(s.conteos?.limpias)) ? `opacity-40` : ``}">
          <input type="checkbox" :disabled="!allClean.length"
                 @change="sel = $event.target.checked ? [...allClean] : []"
                 :checked="allClean.length && sel.length === allClean.length"
                 class="rounded border-slate-300 text-granate-700 focus:ring-granate-300">
          <span x-show="!sel.length">Seleccionar sin alertas</span>
          <span x-show="sel.length" x-cloak><span x-text="sel.length"></span> seleccionada(s)</span>
        </label>
        <div x-show="sel.length" x-cloak class="flex items-center gap-2">
          <button type="button" @click="sel = []" class="text-slate-500 hover:text-slate-700">Cancelar</button>
          <button type="submit" form="bulk"
                  class="inline-flex items-center gap-1.5 rounded-lg bg-exito px-3 py-1.5 text-white font-medium hover:opacity-90">
            <i data-lucide="check-check" class="w-4 h-4"></i> Aprobar selección
          </button>
        </div>
      </div>

      <!-- Cola (filas) -->
      <ul class="divide-y divide-slate-100">
        ${repetir(s.bandeja, (fila118, j118) => `
        <li class="flex items-center gap-3 px-4 sm:px-5 py-3 hover:bg-slate-50/70 ${(fila118?.riesgo === "alto") ? `bg-peligro/[0.03]` : ``}">
          ${(truth(fila118?.aprobable)) ? `
          <input type="checkbox" form="bulk" name="ids" value="${texto(fila118?.conv?.id)}" x-model.number="sel"
                 aria-label="Seleccionar ${texto(fila118?.conv?.titulo)}"
                 class="shrink-0 rounded border-slate-300 text-granate-700 focus:ring-granate-300">
          ` : `
          <span class="shrink-0 w-4"></span>
          `}

          <span class="shrink-0 h-2.5 w-2.5 rounded-full ${(fila118?.riesgo === "alto") ? `bg-peligro` : (fila118?.riesgo === "medio") ? `bg-alerta` : `bg-exito`}"
                title="${(fila118?.riesgo === "alto") ? `Riesgo alto (duplicado)` : (fila118?.riesgo === "medio") ? `Con alertas` : `Sin alertas`}"></span>

          <div class="min-w-0 flex-1">
            <a href="${texto(url({...s, item: fila118}, "core:revisar_convocatoria", fila118?.conv?.id))}?next=${texto(urlencode(s.request?.get_full_path))}"
               class="font-medium text-slate-800 hover:text-granate-700 truncate block">${texto(fila118?.conv?.titulo)}</a>
            <p class="mt-0.5 flex items-center gap-1.5 text-xs text-slate-500 truncate">
              <span class="truncate">${texto(fila118?.conv?.empresa)}</span>
              ${(truth(fila118?.conv?.empresa?.verificada)) ? `
                <i data-lucide="badge-check" class="inline w-3.5 h-3.5 shrink-0 text-exito" title="Empresa verificada"></i>
              ` : (truth(fila118?.conv?.empresa?.es_referencial)) ? `
                <span class="shrink-0 text-slate-400">· referencial</span>
              ` : ``}
              <span class="shrink-0 text-slate-300">·</span>
              <span class="shrink-0">${texto(fila118?.conv?.get_tipo_display)}</span>
            </p>
            <!-- Badges de alerta (texto + ícono) -->
            ${(truth(fila118?.alertas)) ? `
            <div class="mt-1.5 flex flex-wrap gap-1.5">
              ${(contiene(fila118?.alertas, "duplicado")) ? `${v_core_alerta_badge({...s, item: fila118, tipo: "duplicado", sim: fila118?.duplicados?.[0]?.similitud})}` : ``}
              ${(contiene(fila118?.alertas, "incompleta")) ? `${v_core_alerta_badge({...s, item: fila118, tipo: "incompleta"})}` : ``}
              ${(contiene(fila118?.alertas, "baja_transparencia")) ? `${v_core_alerta_badge({...s, item: fila118, tipo: "baja_transparencia"})}` : ``}
              ${(contiene(fila118?.alertas, "exceso_difusion")) ? `${v_core_alerta_badge({...s, item: fila118, tipo: "exceso_difusion"})}` : ``}
            </div>
            ` : ``}
          </div>

          <span class="hidden sm:block shrink-0 w-16 text-right text-xs whitespace-nowrap ${(fila118?.dias >= 3) ? `text-peligro font-medium` : `text-slate-500`}">
            ${(fila118?.dias === 0) ? `hoy` : `hace ${texto(fila118?.dias)}d`}
          </span>
          <span class="hidden md:block shrink-0 w-10 text-right text-xs font-semibold tabular-nums ${(fila118?.conv?.etiqueta_transparencia === "alta") ? `text-exito` : (fila118?.conv?.etiqueta_transparencia === "media") ? `text-alerta` : `text-peligro`}"
                title="Transparencia ${texto(fila118?.conv?.transparencia_pct)}%">${texto(fila118?.conv?.transparencia_pct)}%</span>

          <div class="shrink-0 flex items-center gap-1.5">
            ${(truth(fila118?.aprobable)) ? `
            <form method="post" data-accion="aprobar-directo" data-id="${texto(fila118?.conv?.id)}">

              <input type="hidden" name="next" value="${texto(s.request?.get_full_path)}">
              <button name="accion" value="aprobar" title="Aprobar y publicar"
                      class="inline-flex items-center gap-1 text-sm rounded-lg border border-exito/40 bg-exito/10 text-exito px-2.5 py-1.5 font-medium hover:bg-exito/20">
                <i data-lucide="check" class="w-4 h-4"></i><span class="hidden lg:inline"> Aprobar</span>
              </button>
            </form>
            ` : ``}
            <a href="${texto(url({...s, item: fila118}, "core:revisar_convocatoria", fila118?.conv?.id))}?next=${texto(urlencode(s.request?.get_full_path))}"
               class="inline-flex items-center gap-1 rounded-lg border border-slate-200 text-slate-600 px-2.5 py-1.5 text-sm font-medium hover:bg-slate-100 hover:text-granate-700" title="Revisar en detalle">
              <i data-lucide="search-check" class="w-4 h-4"></i><span class="hidden lg:inline"> Revisar</span>
            </a>
          </div>
        </li>
        `, `
        <li class="py-14 text-center">
          <span class="inline-grid place-items-center h-12 w-12 rounded-full bg-exito/10 text-exito"><i data-lucide="inbox" class="w-6 h-6"></i></span>
          <p class="mt-3 text-sm font-medium text-slate-600">
            ${((truth(s.q)) || (s.filtro !== "todas")) ? `Sin resultados para este filtro.` : `Bandeja vacía. Nada por revisar. 🎉`}
          </p>
          ${((truth(s.q)) || (s.filtro !== "todas")) ? `<a href="${texto(url({...s}, "core:panel_admin"))}" class="mt-1 inline-block text-sm text-granate-700 hover:underline">Limpiar filtros</a>` : ``}
        </li>
        `)}
      </ul>
    </div>
  </section>

  <!-- Config-as-data -->
  <div class="rounded-2xl border border-slate-200 bg-white p-4 sm:p-5 shadow-sm flex flex-col sm:flex-row sm:items-center gap-3">
    <span class="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-granate-50 text-granate-700"><i data-lucide="sliders-horizontal" class="w-5 h-5"></i></span>
    <div class="min-w-0 flex-1">
      <p class="text-sm font-semibold text-slate-800">Configuración del sistema</p>
      <p class="text-xs text-slate-500">Parámetros legales, pesos de transparencia, elegibilidad, taxonomía y empresas/convocatorias referenciales.</p>
    </div>
    <a href="/admin/" class="inline-flex items-center gap-1.5 rounded-lg border border-granate-700 px-4 py-2 text-sm font-medium text-granate-700 hover:bg-granate-50 whitespace-nowrap">
      Abrir Django Admin <i data-lucide="arrow-up-right" class="w-4 h-4"></i>
    </a>
  </div>
</div>`;
}

// core/revisar.html · dashboard_content
export function v_core_revisar_dashboard_content(s) {
  return `<section class="max-w-6xl">
  <nav class="text-sm text-slate-500" aria-label="Ruta">
    <a href="${texto(predeterminado(s.request?.GET?.next, ""))}${(!truth(s.request?.GET?.next)) ? `${texto(url({...s}, "core:panel_admin"))}` : ``}" class="inline-flex items-center gap-1 hover:text-granate-700 hover:underline">
      <i data-lucide="arrow-left" class="w-4 h-4"></i> Bandeja
    </a>
    <span class="mx-1 text-slate-300">/</span>
    <span class="text-slate-700">Revisar</span>
  </nav>

  <!-- Encabezado -->
  <div class="mt-3 flex flex-wrap items-start justify-between gap-4">
    <div class="min-w-0">
      <h1 class="text-2xl font-bold text-granate-700">${texto(s.conv?.titulo)}</h1>
      <p class="mt-1 flex flex-wrap items-center gap-2 text-sm text-slate-600">
        <span class="font-medium text-slate-700">${texto(s.conv?.empresa)}</span>
        ${(truth(s.conv?.empresa?.verificada)) ? `
        <span class="inline-flex items-center gap-1 text-exito"><i data-lucide="badge-check" class="w-4 h-4"></i><span class="sr-only">Empresa </span>verificada</span>
        ` : (truth(s.conv?.empresa?.es_referencial)) ? `
        <span class="text-slate-500">· referencial</span>
        ` : ``}
        <span class="text-slate-300">·</span> ${texto(s.conv?.get_tipo_display)}
      </p>
    </div>
    <div class="flex items-center gap-2">
      ${v_empresas_estado_badge({...s, estado: s.conv?.estado, label: s.conv?.get_estado_display})}
    </div>
  </div>

  <div class="mt-6 grid gap-6 lg:grid-cols-3">
    <!-- Columna principal -->
    <div class="lg:col-span-2 space-y-6">

      ${(truth(s.alertas)) ? `
      <div class="rounded-2xl border border-alerta/30 bg-alerta/5 p-5 shadow-sm">
        <p class="flex items-center gap-2 text-sm font-semibold text-alerta">
          <i data-lucide="alert-triangle" class="w-4 h-4"></i> ${texto(length(s.alertas))} alerta${texto(pluralize(length(s.alertas)))} a revisar
        </p>
        <ul class="mt-3 space-y-2 text-sm text-slate-700">
          ${(contiene(s.alertas, "duplicado")) ? `<li class="flex gap-2"><i data-lucide="copy" class="w-4 h-4 mt-0.5 shrink-0 text-peligro"></i>
            <span>Posible duplicado${(truth(s.duplicados)) ? ` — <strong>${texto(Math.round((s.duplicados?.[0]?.[1]) / (1) * (100)))}%</strong> de similitud con «${texto(s.duplicados?.[0]?.[0]?.titulo)}»` : ``} (ver comparación abajo)</span></li>` : ``}
          ${(contiene(s.alertas, "incompleta")) ? `<li class="flex gap-2"><i data-lucide="file-warning" class="w-4 h-4 mt-0.5 shrink-0 text-alerta"></i>
            <span>Información incompleta${(truth(s.faltantes)) ? ` — falta: ${texto(join(s.faltantes, ", "))}` : ``}</span></li>` : ``}
          ${(contiene(s.alertas, "baja_transparencia")) ? `<li class="flex gap-2"><i data-lucide="eye-off" class="w-4 h-4 mt-0.5 shrink-0 text-alerta"></i>
            <span>Baja transparencia (${texto(s.conv?.transparencia_pct)}%, &lt;50%)</span></li>` : ``}
          ${(contiene(s.alertas, "exceso_difusion")) ? `<li class="flex gap-2"><i data-lucide="megaphone" class="w-4 h-4 mt-0.5 shrink-0 text-dorado"></i>
            <span>Posible exceso de difusión de la empresa (≥ límite en 30 días)</span></li>` : ``}
        </ul>
      </div>
      ` : ``}

      <!-- Ficha -->
      <div class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 class="font-semibold text-slate-800">Detalle de la convocatoria</h2>
        <dl class="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-x-6 gap-y-4">
          ${v_core_dato({...s, label: "Modalidad", valor: s.conv?.get_modalidad_display})}
          ${v_core_dato({...s, label: "Ubicación", valor: s.conv?.ubicacion})}
          ${v_core_dato({...s, label: "Duración estimada", valor: s.conv?.duracion_estimada})}
          <div>
            <dt class="text-xs uppercase tracking-wide text-slate-500">Fecha límite</dt>
            <dd class="mt-0.5 text-sm text-slate-700">${texto(predeterminado(date(s.conv?.fecha_limite, "d/m/Y"), "—"))}</dd>
          </div>
          <div>
            <dt class="text-xs uppercase tracking-wide text-slate-500">Remuneración</dt>
            <dd class="mt-0.5 text-sm text-slate-700">
              ${(truth(s.conv?.salario_confidencial)) ? `<span class="text-alerta">Confidencial</span>
              ` : ((truth(s.conv?.banda_salarial_min)) || (truth(s.conv?.banda_salarial_max))) ? `S/ ${texto(decimalLocal(predeterminado(s.conv?.banda_salarial_min, "?")))} – ${texto(decimalLocal(predeterminado(s.conv?.banda_salarial_max, "?")))}
              ` : (truth(s.conv?.subvencion_remuneracion)) ? `S/ ${texto(decimalLocal(s.conv?.subvencion_remuneracion))}
              ` : `—`}
            </dd>
          </div>
          ${v_core_dato({...s, label: "N.º de vacantes", valor: s.conv?.vacantes})}
          ${(truth(s.conv?.jornada_horas)) ? `<div><dt class="text-xs uppercase tracking-wide text-slate-500">Jornada</dt><dd class="mt-0.5 text-sm text-slate-700">${texto(s.conv?.jornada_horas)} h/sem</dd></div>` : ``}
          ${v_core_dato({...s, label: "Régimen", valor: s.conv?.regimen})}
          <div>
            <dt class="text-xs uppercase tracking-wide text-slate-500">No discriminación</dt>
            <dd class="mt-0.5 text-sm">
              ${(truth(s.conv?.no_discriminacion)) ? `<span class="inline-flex items-center gap-1 text-exito"><i data-lucide="check" class="w-4 h-4"></i> Declarada</span>` : `<span class="inline-flex items-center gap-1 text-peligro"><i data-lucide="x" class="w-4 h-4"></i> No declarada</span>`}
            </dd>
          </div>
          <div class="sm:col-span-2">
            <dt class="text-xs uppercase tracking-wide text-slate-500">Medio de postulación</dt>
            <dd class="mt-0.5 text-sm text-slate-700 break-words">
              ${(truth(s.conv?.medio_postulacion)) ? `
                ${(contiene(s.conv?.medio_postulacion, "://")) ? `<a href="${texto(s.conv?.medio_postulacion)}" target="_blank" rel="noopener" class="text-granate-700 hover:underline">${texto(s.conv?.medio_postulacion)}</a>
                ` : `${texto(s.conv?.medio_postulacion)}`}
              ` : `—`}
              ${(truth(s.conv?.email_contacto)) ? ` · <a href="mailto:${texto(s.conv?.email_contacto)}" class="text-granate-700 hover:underline">${texto(s.conv?.email_contacto)}</a>` : ``}
            </dd>
          </div>
          ${(truth(s.carreras_objetivo)) ? `
          <div class="sm:col-span-2">
            <dt class="text-xs uppercase tracking-wide text-slate-500">Carreras objetivo</dt>
            <dd class="mt-1 flex flex-wrap gap-1.5">
              ${repetir(s.carreras_objetivo, (fila126, j126) => `<span class="rounded-full bg-slate-100 text-slate-600 text-xs px-2 py-0.5">${texto(fila126)}</span>`)}
            </dd>
          </div>
          ` : ``}
        </dl>

        ${(truth(s.conv?.descripcion)) ? `
        <div class="mt-5 pt-5 border-t border-slate-100">
          <h3 class="text-xs uppercase tracking-wide text-slate-500">Descripción y requisitos</h3>
          <p class="mt-1 text-sm text-slate-700 whitespace-pre-line">${texto(s.conv?.descripcion)}</p>
        </div>
        ` : ``}
        ${(truth(s.conv?.beneficios)) ? `
        <div class="mt-4">
          <h3 class="text-xs uppercase tracking-wide text-slate-500">Beneficios</h3>
          <p class="mt-1 text-sm text-slate-700 whitespace-pre-line">${texto(s.conv?.beneficios)}</p>
        </div>
        ` : ``}
      </div>

      <!-- Comparador de duplicado -->
      ${(truth(s.duplicados)) ? `
      <div class="rounded-2xl border border-peligro/40 bg-peligro/5 p-5 shadow-sm">
        <h2 class="flex flex-wrap items-center gap-2 font-semibold text-peligro">
          <i data-lucide="copy" class="w-4 h-4"></i> Posible duplicado
        </h2>
        <!-- Medidor de similitud -->
        <div class="mt-3">
          <div class="flex items-center justify-between text-xs">
            <span class="text-slate-500">Similitud del título (pg_trgm)</span>
            <span class="font-bold tabular-nums text-peligro">${texto(Math.round((s.duplicados?.[0]?.[1]) / (1) * (100)))}%</span>
          </div>
          <div class="mt-1.5 h-2 rounded-full bg-white overflow-hidden" role="img" aria-label="Similitud ${texto(Math.round((s.duplicados?.[0]?.[1]) / (1) * (100)))} por ciento">
            <div class="h-full rounded-full bg-peligro" style="width: ${texto(Math.round((s.duplicados?.[0]?.[1]) / (1) * (100)))}%"></div>
          </div>
        </div>
        <div class="mt-4 grid sm:grid-cols-2 gap-4 text-sm">
          <div class="rounded-xl border border-slate-200 bg-white p-3">
            <p class="text-xs uppercase tracking-wide text-slate-500">Esta convocatoria</p>
            <p class="mt-1 font-medium text-slate-800">${texto(s.conv?.titulo)}</p>
            <p class="mt-1 text-xs text-slate-500">Creada ${texto(date(s.conv?.creada_en, "d/m/Y"))} · transparencia ${texto(s.conv?.transparencia_pct)}%</p>
          </div>
          <div class="rounded-xl border border-slate-200 bg-white p-3">
            <p class="text-xs uppercase tracking-wide text-slate-500">Ya registrada</p>
            <a href="${texto(url({...s}, "core:revisar_convocatoria", s.duplicados?.[0]?.[0]?.id))}" class="mt-1 block font-medium text-granate-700 hover:underline">${texto(s.duplicados?.[0]?.[0]?.titulo)}</a>
            <p class="mt-1 text-xs text-slate-500">Creada ${texto(date(s.duplicados?.[0]?.[0]?.creada_en, "d/m/Y"))} · ${texto(s.duplicados?.[0]?.[0]?.get_estado_display)}</p>
          </div>
        </div>
        ${(length(s.duplicados) > 1) ? `
        <p class="mt-3 text-xs text-slate-500">+ ${texto(add(length(s.duplicados), "-1"))} otra(s) coincidencia(s) de la misma empresa en los últimos 30 días.</p>
        ` : ``}
      </div>
      ` : ``}

      <!-- Empresa -->
      <div class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 class="flex items-center gap-2 font-semibold text-slate-800">
          <i data-lucide="building-2" class="w-4 h-4 text-granate-700"></i> Empresa
        </h2>
        <dl class="mt-3 grid grid-cols-1 sm:grid-cols-2 gap-x-6 gap-y-3 text-sm">
          <div><dt class="text-xs uppercase tracking-wide text-slate-500">Razón social</dt><dd class="mt-0.5 text-slate-700">${texto(s.conv?.empresa?.razon_social)}</dd></div>
          <div><dt class="text-xs uppercase tracking-wide text-slate-500">RUC</dt><dd class="mt-0.5 text-slate-700 tabular-nums">${texto(s.conv?.empresa?.ruc || "—")}</dd></div>
          <div><dt class="text-xs uppercase tracking-wide text-slate-500">Estado</dt><dd class="mt-0.5 text-slate-700">${texto(s.conv?.empresa?.get_estado_display)}${(truth(s.conv?.empresa?.es_referencial)) ? ` · referencial` : ``}</dd></div>
          ${((truth(s.conv?.empresa?.web)) || (truth(s.conv?.empresa?.linkedin))) ? `
          <div><dt class="text-xs uppercase tracking-wide text-slate-500">Enlaces</dt><dd class="mt-0.5 flex gap-3">
            ${(truth(s.conv?.empresa?.web)) ? `<a href="${texto(s.conv?.empresa?.web)}" target="_blank" rel="noopener" class="text-granate-700 hover:underline">Web</a>` : ``}
            ${(truth(s.conv?.empresa?.linkedin)) ? `<a href="${texto(s.conv?.empresa?.linkedin)}" target="_blank" rel="noopener" class="text-granate-700 hover:underline">LinkedIn</a>` : ``}
          </dd></div>
          ` : ``}
        </dl>
      </div>
    </div>

    <!-- Panel de acciones (sticky) -->
    <aside class="lg:sticky lg:top-20 h-max">
      <form data-accion="revision" method="post" data-comentario="${texto(s.conv?.comentario_revision)}" x-data="{ c: $el.dataset.comentario }"
            class="rounded-2xl border border-slate-200 bg-white p-5 space-y-4 shadow-sm">

        <input type="hidden" name="next" value="${texto(s.request?.GET?.next)}">
        <div>
          <p class="text-xs uppercase tracking-wide text-slate-500">Transparencia</p>
          <div class="mt-2">${v_convocatorias_transparencia({...s, et: s.conv?.etiqueta_transparencia, pct: s.conv?.transparencia_pct, variant: "bar"})}</div>
        </div>

        <div class="pt-1">
          <label for="comentario" class="text-sm font-medium text-slate-700">Comentario</label>
          <p class="text-xs text-slate-500">Obligatorio para observar; opcional al rechazar.</p>
          <textarea name="comentario" id="comentario" rows="4" x-model="c"
                    placeholder="Motivo de la observación o rechazo…"
                    class="w-full mt-1.5 border border-slate-300 rounded-lg p-2 text-sm focus:outline-none focus:ring-2 focus:ring-granate-200 focus:border-granate-400"></textarea>
        </div>

        <div class="space-y-2">
          ${s.puede_aprobar ? `<button name="accion" value="aprobar"
                  class="w-full inline-flex items-center justify-center gap-2 rounded-lg bg-exito px-4 py-2.5 text-white font-medium hover:opacity-90"
                  @click="$el.closest('form').dataset.submitting='1'">
            <i data-lucide="check" class="w-4 h-4"></i> Aprobar y publicar
          </button>` : ""}
          ${s.puede_observar ? `<button name="accion" value="observar" :disabled="!c.trim()"
                  :title="!c.trim() ? 'Escribe un comentario para observar' : ''"
                  class="w-full inline-flex items-center justify-center gap-2 rounded-lg border border-alerta/50 text-alerta px-4 py-2.5 font-medium hover:bg-alerta/5 disabled:opacity-40 disabled:cursor-not-allowed">
            <i data-lucide="message-square-warning" class="w-4 h-4"></i> Observar
          </button>` : ""}
          ${s.puede_rechazar ? `<button name="accion" value="rechazar"
                  @click="if (!confirm('¿Rechazar esta convocatoria? Es una acción definitiva.')) $event.preventDefault()"
                  class="w-full inline-flex items-center justify-center gap-2 rounded-lg text-peligro px-4 py-2.5 text-sm font-medium hover:bg-peligro/5">
            <i data-lucide="x" class="w-4 h-4"></i> Rechazar
          </button>` : ""}
        </div>
      </form>
    </aside>
  </div>
</section>`;
}
