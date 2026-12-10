import { texto, truth, repetir, predeterminado, pluralize, timesince } from "./marcado.js";

// notificaciones/lista.html · dashboard_content
export function v_notificaciones_lista_dashboard_content(s) {
  return `<div class="mx-auto max-w-3xl">


  <div class="flex flex-wrap items-end justify-between gap-3">
    <div>
      <h1 class="text-2xl sm:text-3xl font-bold tracking-tight text-slate-900">Notificaciones</h1>
      <p class="mt-1.5 text-sm text-slate-500">Tu centro de actividad en CONECTA UNSA.</p>
    </div>
    ${(truth(s.sin_leer)) ? `
    <span class="inline-flex items-center gap-1.5 rounded-full bg-granate-50 px-3 py-1 text-xs font-semibold text-granate-700">
      <span class="h-1.5 w-1.5 rounded-full bg-granate-600"></span>${texto(s.sin_leer)} sin leer
    </span>
    <form method="post" data-accion="avisos-todos">
      <button type="submit" class="text-xs font-medium text-granate-700 hover:underline">Marcar todo el buzón</button>
    </form>
    ` : `
    <span class="inline-flex items-center gap-1.5 rounded-full bg-exito/10 px-3 py-1 text-xs font-semibold text-exito">
      <i data-lucide="check" class="w-3.5 h-3.5"></i> Todo al día
    </span>
    `}
  </div>


  <ul class="mt-6 space-y-3">
    ${repetir(s.notificaciones, (fila14, j14) => `
    <li>
      <a href="${texto(predeterminado(fila14?.url, "#"))}"
         class="group block rounded-2xl border p-4 sm:p-5 shadow-sm transition hover:shadow-md
                ${(!truth(fila14?.leido)) ? `border-granate-200 bg-granate-50/30` : `border-slate-200 bg-white`}">
        <div class="flex items-start gap-4">

          <span class="grid h-11 w-11 shrink-0 place-items-center rounded-xl
            ${(fila14?.tipo === "observada") ? `bg-alerta/10 text-alerta
            ` : (fila14?.tipo === "nueva_pertinente") ? `bg-exito/10 text-exito
            ` : (fila14?.tipo === "fecha_limite") ? `bg-peligro/10 text-peligro
            ` : `bg-granate-50 text-granate-700`}">
            <i data-lucide="${(fila14?.tipo === "observada") ? `wrench` : (fila14?.tipo === "nueva_pertinente") ? `sparkles` : (fila14?.tipo === "fecha_limite") ? `calendar-clock` : (fila14?.tipo === "resumen") ? `mail` : `bell`}" class="w-5 h-5"></i>
          </span>

          <div class="min-w-0 flex-1">
            <div class="flex flex-wrap items-center gap-2">
              <span class="inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium
                ${(fila14?.tipo === "observada") ? `bg-alerta/10 text-alerta
                ` : (fila14?.tipo === "nueva_pertinente") ? `bg-exito/10 text-exito
                ` : (fila14?.tipo === "fecha_limite") ? `bg-peligro/10 text-peligro
                ` : `bg-slate-100 text-slate-600`}">${texto(fila14?.get_tipo_display)}</span>
              ${(!truth(fila14?.leido)) ? `
              <span class="inline-flex items-center gap-1 text-xs font-semibold text-granate-700">
                <span class="h-1.5 w-1.5 rounded-full bg-granate-600"></span> Nuevo
              </span>
              ` : ``}
            </div>
            <p class="mt-1.5 text-sm font-medium text-slate-800 leading-relaxed">${texto(fila14?.mensaje)}</p>
            <p class="mt-1.5 text-xs text-slate-500">hace ${texto(timesince(fila14?.creado_en))}</p>
          </div>

          ${(truth(fila14?.url)) ? `
          <i data-lucide="chevron-right" class="mt-1 w-4 h-4 shrink-0 text-slate-300 transition-transform group-hover:translate-x-0.5 group-hover:text-slate-500"></i>
          ` : ``}
        </div>
      </a>
      ${!fila14?.leido ? `<button type="button" data-accion="aviso-leido" data-id="${texto(fila14?.id)}"
        class="ml-4 mt-1.5 text-xs font-medium text-granate-700 hover:underline">Marcar como leída</button>` : ""}
    </li>
    `, `
    <li class="rounded-2xl border border-dashed border-slate-300 px-4 py-16 text-center">
      <div class="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-granate-50 text-granate-700">
        <i data-lucide="bell-off" class="w-7 h-7"></i>
      </div>
      <p class="mt-4 font-semibold text-slate-700">Sin notificaciones</p>
      <p class="mt-1 text-sm text-slate-500">Aquí verás avisos de convocatorias, fechas límite y comunicados.</p>
    </li>
    `)}
  </ul>
</div>`;
}

// notificaciones/institucionales.html · dashboard_content
export function v_notificaciones_institucionales_dashboard_content(s) {
  return `
<div class="max-w-2xl">
  <div class="flex items-start gap-3 rounded-2xl border border-granate-100 bg-granate-50/50 p-4">
    <span class="shrink-0 h-9 w-9 rounded-full bg-white text-granate-700 grid place-items-center">
      <i data-lucide="megaphone" class="w-4 h-4"></i>
    </span>
    <div>
      <p class="text-sm font-semibold text-slate-800">Comunicados oficiales de la UNSA</p>
      <p class="text-sm text-slate-600">
        ${(truth(s.sin_leer)) ? `Tienes ${texto(s.sin_leer)} mensaje${texto(pluralize(s.sin_leer))} sin leer.` : `Estás al día con los comunicados.`}
      </p>
      ${s.sin_leer ? `<form method="post" data-accion="avisos-canal">
        <button type="submit" class="mt-1 text-xs font-medium text-granate-700 hover:underline">Marcar comunicados visibles</button>
      </form>` : ""}
    </div>
  </div>

  <ul class="mt-5 space-y-3">
    ${repetir(s.mensajes, (fila12, j12) => `
    <li class="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm ${(!truth(fila12?.leido)) ? `ring-1 ring-granate-100` : ``}">
      <div class="flex items-start gap-3">
        <span class="shrink-0 mt-0.5 h-9 w-9 rounded-full bg-granate-50 text-granate-700 grid place-items-center">
          <i data-lucide="landmark" class="w-4 h-4"></i>
        </span>
        <div class="min-w-0 flex-1">
          <p class="text-sm text-slate-800 leading-relaxed">${texto(fila12?.mensaje)}</p>
          <div class="mt-1 flex items-center gap-2 text-xs text-slate-400">
            <span>hace ${texto(timesince(fila12?.creado_en))}</span>
            ${(truth(fila12?.url)) ? `<a href="${texto(fila12?.url)}" class="text-granate-700 underline">Ver más</a>` : ``}
          </div>
        </div>
      </div>
    </li>
    `, `
    <li class="rounded-2xl border border-dashed border-slate-300 px-4 py-12 text-center">
      <div class="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-granate-50 text-granate-700">
        <i data-lucide="inbox" class="w-6 h-6"></i>
      </div>
      <p class="mt-3 font-medium text-slate-700">No hay comunicados todavía</p>
      <p class="mt-1 text-sm text-slate-500">Aquí verás los mensajes oficiales de la universidad.</p>
    </li>
    `)}
  </ul>
</div>`;
}
