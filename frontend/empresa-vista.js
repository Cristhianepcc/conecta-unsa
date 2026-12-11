import { texto, marca, truth, url, estatico, imagen, contiene, repetir, first, upper, pluralize, join, slice, lower } from "./marcado.js";
import { v_empresas_delta, v_empresas_estado_badge, v_convocatorias_transparencia, v_empresas_fecha_limite, v_notificaciones_fila, v_convocatorias_tri_estado, v_convocatorias_panel_transparencia } from "./componentes-vista.js";

// empresas/dashboard.html · dashboard_content
export function v_empresas_dashboard_dashboard_content(s) {
  return `<div class="max-w-screen-2xl space-y-6">

  ${(!truth(s.puede_publicar)) ? `

  <section class="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-sm">
    <div class="flex flex-col sm:flex-row sm:items-center gap-4">
      <span class="grid h-14 w-14 shrink-0 place-items-center rounded-2xl bg-alerta/10 text-alerta">
        <i data-lucide="shield-alert" class="w-7 h-7"></i>
      </span>
      <div class="min-w-0 flex-1">
        <div class="flex flex-wrap items-center gap-2">
          <h2 class="text-xl font-bold text-slate-800">${texto(s.empresa?.razon_social)}</h2>
          <span class="inline-flex items-center gap-1.5 rounded-full bg-alerta/10 text-alerta px-2.5 py-0.5 text-xs font-medium">
            <i data-lucide="clock" class="w-3.5 h-3.5"></i> En verificación
          </span>
        </div>
        <p class="mt-1 text-sm text-slate-600">
          La universidad revisa tus datos para proteger a los egresados. Suele tomar
          1–2 días hábiles; te avisaremos por correo cuando puedas publicar.
        </p>
      </div>
    </div>


    <ol class="mt-6 flex items-center overflow-x-auto pb-1" aria-label="Estado del trámite">
      <li class="flex items-center gap-2 shrink-0 text-exito">
        <span class="h-8 w-8 rounded-full bg-exito text-white grid place-items-center"><i data-lucide="check" class="w-4 h-4"></i></span>
        <span class="text-sm font-medium">Registro</span>
      </li>
      <span class="mx-3 h-px w-10 bg-slate-200 shrink-0"></span>
      <li class="flex items-center gap-2 shrink-0 text-alerta" aria-current="step">
        <span class="h-8 w-8 rounded-full bg-alerta text-white grid place-items-center"><i data-lucide="clock" class="w-4 h-4"></i></span>
        <span class="text-sm font-medium">En revisión</span>
      </li>
      <span class="mx-3 h-px w-10 bg-slate-200 shrink-0"></span>
      <li class="flex items-center gap-2 shrink-0 text-slate-500">
        <span class="h-8 w-8 rounded-full bg-slate-100 text-slate-500 grid place-items-center text-sm font-semibold">3</span>
        <span class="text-sm">Activa</span>
      </li>
    </ol>
  </section>


  <div class="grid gap-6 lg:grid-cols-3">
    <section class="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-sm">
      <h3 class="flex items-center gap-2 font-semibold text-slate-800">
        <i data-lucide="building-2" class="w-4 h-4 text-granate-700"></i> Adelanta tu perfil
      </h3>
      <p class="mt-2 text-sm text-slate-600">Un perfil completo agiliza tu verificación y genera más confianza.</p>
      <div class="mt-4">
        <div class="flex items-center justify-between text-xs">
          <span class="text-slate-500">Perfil completo</span>
          <span class="font-semibold text-granate-700">${texto(s.completitud?.pct)}%</span>
        </div>
        <div class="mt-1 h-2 rounded-full bg-slate-100 overflow-hidden">
          <div class="h-full rounded-full bg-granate-600" style="width: ${texto(s.completitud?.pct)}%"></div>
        </div>
      </div>
      ${(s.completitud?.pct < 100) ? `
      <ul class="mt-4 space-y-2 text-sm">
        ${repetir(s.completitud?.items, (fila18, j18) => `${(!truth(fila18?.ok)) ? `
        <li class="flex items-center gap-2 text-slate-600">
          <i data-lucide="circle" class="w-4 h-4 shrink-0 text-slate-300"></i> Falta: ${texto(lower(fila18?.label))}
        </li>
        ` : ``}`)}
      </ul>
      <a href="${texto(url({...s}, "empresas:editar_perfil"))}"
         class="mt-4 inline-flex items-center gap-1.5 text-sm font-medium text-granate-700 hover:underline">
        <i data-lucide="user-round-pen" class="w-4 h-4"></i> Completar perfil
      </a>
      ` : `
      <p class="mt-4 flex items-center gap-2 text-sm text-exito"><i data-lucide="check-circle-2" class="w-4 h-4"></i> Perfil completo</p>
      `}
    </section>

    <section class="lg:col-span-2 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-sm">
      <h3 class="flex items-center gap-2 font-semibold text-slate-800">
        <i data-lucide="sparkles" class="w-4 h-4 text-granate-700"></i> Buenas prácticas para publicar
      </h3>
      <p class="mt-2 text-sm text-slate-600">Cuando se active tu cuenta, estas claves harán que tus convocatorias lleguen a más egresados.</p>
      <ul class="mt-4 grid gap-3 sm:grid-cols-2">
        <li class="flex items-start gap-3 rounded-xl border border-slate-200 p-3">
          <i data-lucide="banknote" class="w-5 h-5 text-granate-700 shrink-0 mt-0.5"></i>
          <span><span class="block text-sm font-medium text-slate-700">Muestra la banda salarial</span><span class="block text-xs text-slate-500">Es lo que más sube tu transparencia y atrae postulantes.</span></span>
        </li>
        <li class="flex items-start gap-3 rounded-xl border border-slate-200 p-3">
          <i data-lucide="list-checks" class="w-5 h-5 text-granate-700 shrink-0 mt-0.5"></i>
          <span><span class="block text-sm font-medium text-slate-700">Detalla funciones y requisitos</span><span class="block text-xs text-slate-500">Descripciones completas reciben más postulaciones de calidad.</span></span>
        </li>
        <li class="flex items-start gap-3 rounded-xl border border-slate-200 p-3">
          <i data-lucide="accessibility" class="w-5 h-5 text-granate-700 shrink-0 mt-0.5"></i>
          <span><span class="block text-sm font-medium text-slate-700">Convoca con equidad</span><span class="block text-xs text-slate-500">Indica si tu oferta es abierta a personas con discapacidad.</span></span>
        </li>
        <li class="flex items-start gap-3 rounded-xl border border-slate-200 p-3">
          <i data-lucide="book-open" class="w-5 h-5 text-granate-700 shrink-0 mt-0.5"></i>
          <a href="${texto(url({...s}, "core:como_funciona"))}" class="group"><span class="block text-sm font-medium text-slate-700 group-hover:text-granate-700">Lee la guía completa</span><span class="block text-xs text-slate-500">Plantillas y criterios de publicación.</span></a>
        </li>
      </ul>
    </section>
  </div>
  ` : `

  <div x-data="{ filtro: 'todas' }" class="space-y-6">


  <section class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">

    <div class="relative px-5 sm:px-6 py-5 sm:py-6 bg-granate-800">
      <img src="${texto(estatico("img/campus.jpg"))}" alt="" aria-hidden="true"
           class="absolute inset-y-0 right-0 h-full w-2/3 object-cover opacity-25">
      <div class="absolute inset-0 bg-gradient-to-r from-granate-900 via-granate-800/95 to-granate-800/30"></div>
      <div class="relative flex flex-col lg:flex-row lg:items-center gap-5">
        <div class="flex items-center gap-4 min-w-0">
          ${(truth(s.empresa?.logo_src)) ? `
          <img src="${texto(imagen(s.empresa?.logo_src))}" alt="" class="h-14 w-14 shrink-0 rounded-2xl object-cover bg-white ring-2 ring-white/30">
          ` : `
          <span class="h-14 w-14 shrink-0 rounded-2xl bg-white/15 text-white grid place-items-center text-xl font-bold ring-2 ring-white/30">
            ${texto(upper(first(s.empresa?.razon_social)))}
          </span>
          `}
          <div class="min-w-0">
            <p class="text-xs font-medium text-white/70">Bienvenida de vuelta</p>
            <div class="flex flex-wrap items-center gap-2">
              <h2 class="text-xl sm:text-2xl font-bold text-white truncate">${texto(s.empresa?.razon_social)}</h2>
              ${(truth(s.empresa?.verificada)) ? `
              <span class="inline-flex items-center gap-1.5 rounded-full bg-white/15 text-white px-2.5 py-0.5 text-xs font-medium ring-1 ring-white/25">
                <i data-lucide="badge-check" class="w-3.5 h-3.5"></i> Verificada
              </span>
              ` : `
              <span class="inline-flex items-center gap-1.5 rounded-full bg-white/15 text-white px-2.5 py-0.5 text-xs font-medium ring-1 ring-white/25">
                <i data-lucide="circle-check" class="w-3.5 h-3.5"></i> Cuenta activa
              </span>
              `}
            </div>
            <p class="mt-0.5 text-sm text-white/75 truncate">
              ${(truth(s.empresa?.nombre_comercial)) ? `${texto(s.empresa?.nombre_comercial)} · ` : ``}Recluta talento de la UNSA con transparencia
            </p>
          </div>
        </div>

        <a href="${texto(url({...s}, "empresas:publicar"))}"
           class="lg:ml-auto inline-flex items-center justify-center gap-2 rounded-xl bg-white px-5 py-2.5 text-sm font-semibold text-granate-800 hover:bg-granate-50 whitespace-nowrap shadow-sm">
          <i data-lucide="plus" class="w-4 h-4"></i> Publicar convocatoria
        </a>
      </div>
    </div>


    <dl class="grid grid-cols-2 lg:grid-cols-4 gap-3 p-5 sm:p-6">
      <div class="rounded-xl border border-slate-200 p-4">
        <dt class="flex items-center gap-2 text-xs font-medium text-slate-500">
          <span class="grid h-7 w-7 place-items-center rounded-lg bg-granate-50 text-granate-700"><i data-lucide="megaphone" class="w-4 h-4"></i></span>
          Publicaciones activas
        </dt>
        <dd class="mt-2 text-2xl font-bold text-slate-800 leading-none">${texto(s.metricas?.activas)}</dd>
        <dd class="mt-1.5 text-xs text-slate-500">en difusión ahora</dd>
      </div>
      <div class="rounded-xl border border-slate-200 p-4">
        <dt class="flex items-center gap-2 text-xs font-medium text-slate-500">
          <span class="grid h-7 w-7 place-items-center rounded-lg bg-granate-50 text-granate-700"><i data-lucide="users" class="w-4 h-4"></i></span>
          Egresados alcanzados
        </dt>
        <dd class="mt-2 text-2xl font-bold text-slate-800 leading-none">${texto(s.metricas?.alcance)}</dd>
        <dd class="mt-1.5 text-xs text-slate-500">afines a tus activas</dd>
      </div>
      <div class="rounded-xl border border-slate-200 p-4">
        <dt class="flex items-center gap-2 text-xs font-medium text-slate-500">
          <span class="grid h-7 w-7 place-items-center rounded-lg bg-granate-50 text-granate-700"><i data-lucide="eye" class="w-4 h-4"></i></span>
          Vistas
        </dt>
        <dd class="mt-2 flex items-baseline gap-2"><span class="text-2xl font-bold text-slate-800 leading-none">${texto(s.metricas?.vistas?.total)}</span>${v_empresas_delta({...s, delta: s.metricas?.vistas?.delta})}</dd>
        <dd class="mt-1.5 text-xs text-slate-500">acumuladas · vs. 7 días previos</dd>
      </div>
      <div class="rounded-xl border border-slate-200 p-4">
        <dt class="flex items-center gap-2 text-xs font-medium text-slate-500">
          <span class="grid h-7 w-7 place-items-center rounded-lg bg-granate-50 text-granate-700"><i data-lucide="check-check" class="w-4 h-4"></i></span>
          Publicadas
        </dt>
        <dd class="mt-2 text-2xl font-bold text-slate-800 leading-none">${texto(s.metricas?.publicadas)}</dd>
        <dd class="mt-1.5 text-xs text-slate-500">histórico de la empresa</dd>
      </div>
    </dl>
  </section>


  ${((truth(s.atencion?.observadas)) || (truth(s.atencion?.por_vencer))) ? `
  <div class="rounded-2xl border border-alerta/30 bg-alerta/5 p-4 flex flex-col sm:flex-row sm:items-center gap-3">
    <span class="grid h-9 w-9 shrink-0 place-items-center rounded-lg bg-alerta/15 text-alerta"><i data-lucide="alert-triangle" class="w-5 h-5"></i></span>
    <div class="flex-1 min-w-0">
      <p class="text-sm font-semibold text-slate-800">Requiere tu atención</p>
      <p class="text-sm text-slate-600">
        ${(truth(s.atencion?.observadas)) ? `<strong class="text-alerta">${texto(s.atencion?.observadas)}</strong> por corregir` : ``}
        ${((truth(s.atencion?.observadas)) && (truth(s.atencion?.por_vencer))) ? ` · ` : ``}
        ${(truth(s.atencion?.por_vencer)) ? `<strong class="text-alerta">${texto(s.atencion?.por_vencer)}</strong> por vencer esta semana` : ``}
      </p>
    </div>
    <div class="flex flex-wrap gap-2 shrink-0">
      ${(truth(s.atencion?.obs_unica)) ? `
        <a href="${texto(url({...s}, "empresas:editar", s.atencion?.obs_unica?.id))}"
           class="inline-flex items-center gap-1.5 rounded-lg bg-alerta px-3 py-1.5 text-sm font-medium text-white hover:opacity-90">
          <i data-lucide="wrench" class="w-4 h-4"></i> Corregir y reenviar
        </a>
      ` : (truth(s.atencion?.observadas)) ? `
        <button type="button"
                @click="filtro='observada'; document.getElementById('lista-conv')?.scrollIntoView({behavior:'smooth', block:'start'})"
                class="inline-flex items-center gap-1.5 rounded-lg bg-alerta px-3 py-1.5 text-sm font-medium text-white hover:opacity-90">
          <i data-lucide="wrench" class="w-4 h-4"></i> Ver ${texto(s.atencion?.observadas)} por corregir
        </button>
      ` : ``}
    </div>
  </div>
  ` : ``}


  <div class="grid gap-6 lg:grid-cols-3">

    <div id="lista-conv" class="scroll-mt-20 lg:col-span-2 rounded-2xl border border-slate-200 bg-white shadow-sm">
      <div class="flex items-center justify-between gap-3 p-5 border-b border-slate-100">
        <h3 class="font-semibold text-slate-800">Mis convocatorias</h3>
        <a href="${texto(url({...s}, "empresas:publicar"))}"
           class="inline-flex items-center gap-1.5 rounded-lg bg-granate-700 px-3 py-1.5 text-white text-sm hover:bg-granate-800">
          <i data-lucide="plus" class="w-4 h-4"></i> Publicar
        </a>
      </div>

      ${(truth(s.convocatorias)) ? `

      <div class="flex flex-wrap items-center gap-1 px-5 pt-4 text-sm" role="tablist" aria-label="Filtrar por estado">
        <button type="button" role="tab" @click="filtro='todas'" :aria-selected="filtro==='todas'"
                :class="filtro==='todas' ? 'bg-granate-50 text-granate-700 font-medium' : 'text-slate-500 hover:bg-slate-100'"
                class="rounded-lg px-3 py-1.5">Todas <span class="text-xs opacity-70">${texto(s.conteos?.todas)}</span></button>
        ${(truth(s.conteos?.publicada)) ? `<button type="button" role="tab" @click="filtro='publicada'" :aria-selected="filtro==='publicada'" :class="filtro==='publicada' ? 'bg-granate-50 text-granate-700 font-medium' : 'text-slate-500 hover:bg-slate-100'" class="rounded-lg px-3 py-1.5">Activas <span class="text-xs opacity-70">${texto(s.conteos?.publicada)}</span></button>` : ``}
        ${(truth(s.conteos?.pendiente)) ? `<button type="button" role="tab" @click="filtro='pendiente'" :aria-selected="filtro==='pendiente'" :class="filtro==='pendiente' ? 'bg-granate-50 text-granate-700 font-medium' : 'text-slate-500 hover:bg-slate-100'" class="rounded-lg px-3 py-1.5">En revisión <span class="text-xs opacity-70">${texto(s.conteos?.pendiente)}</span></button>` : ``}
        ${(truth(s.conteos?.observada)) ? `<button type="button" role="tab" @click="filtro='observada'" :aria-selected="filtro==='observada'" :class="filtro==='observada' ? 'bg-alerta/10 text-alerta font-medium' : 'text-slate-500 hover:bg-slate-100'" class="rounded-lg px-3 py-1.5">Observadas <span class="text-xs opacity-70">${texto(s.conteos?.observada)}</span></button>` : ``}
        ${(truth(s.conteos?.borrador)) ? `<button type="button" role="tab" @click="filtro='borrador'" :aria-selected="filtro==='borrador'" :class="filtro==='borrador' ? 'bg-granate-50 text-granate-700 font-medium' : 'text-slate-500 hover:bg-slate-100'" class="rounded-lg px-3 py-1.5">Borradores <span class="text-xs opacity-70">${texto(s.conteos?.borrador)}</span></button>` : ``}
      </div>


      <div class="hidden md:block overflow-x-auto">
        <table class="w-full text-sm">
          <thead class="bg-slate-50 text-slate-500 text-left">
            <tr>
              <th class="px-5 py-2.5 font-medium">Título</th>
              <th class="px-4 py-2.5 font-medium">Estado</th>
              <th class="px-4 py-2.5 font-medium">Transparencia</th>
              <th class="px-4 py-2.5 font-medium">Fecha límite</th>
              <th class="px-5 py-2.5"><span class="sr-only">Acciones</span></th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100">
            ${repetir(s.convocatorias, (fila147, j147) => `
            <tr data-estado="${texto(fila147?.estado)}" x-show="filtro==='todas' || filtro===$el.dataset.estado"
                class="group ${(fila147?.estado === "observada") ? `bg-alerta/5 !border-b-0` : ``} hover:bg-slate-50/70">
              <td class="px-5 py-3 align-top">
                <p class="font-medium text-slate-800">${texto(fila147?.titulo)}</p>
                <p class="text-xs text-slate-500 mt-0.5">${texto(fila147?.get_tipo_display)}</p>
                ${(truth(fila147?.faltan_transp)) ? `
                <a href="${texto(url({...s, c: fila147}, "empresas:editar", fila147?.id))}"
                   class="mt-1 inline-flex items-center gap-1 text-xs text-slate-500 hover:text-granate-700">
                  <i data-lucide="arrow-up-circle" class="w-3.5 h-3.5"></i> +${texto(fila147?.faltan_transp?.[0]?.puntos)}% si agregas ${texto(lower(fila147?.faltan_transp?.[0]?.etiqueta))}
                </a>
                ` : ``}
              </td>
              <td class="px-4 py-3 align-top">${v_empresas_estado_badge({...s, c: fila147, estado: fila147?.estado, label: fila147?.get_estado_display})}</td>
              <td class="px-4 py-3 align-top">
                ${v_convocatorias_transparencia({...s, c: fila147, et: fila147?.etiqueta_transparencia, pct: fila147?.transparencia_pct, variant: "bar"})}
              </td>
              <td class="px-4 py-3 align-top">${v_empresas_fecha_limite({...s, c: fila147, fecha: fila147?.fecha_limite, dias: fila147?.dias_restantes})}</td>
              <td class="px-5 py-3 align-top">
                <div class="flex items-center justify-end gap-3">
                  <a href="${texto(url({...s, c: fila147}, "convocatorias:detalle", fila147?.id))}" class="text-slate-400 hover:text-granate-700" title="Ver detalle" aria-label="Ver detalle de ${texto(fila147?.titulo)}"><i data-lucide="eye" class="w-4 h-4"></i></a>
                  <a href="${texto(url({...s, c: fila147}, "empresas:editar", fila147?.id))}"
                     class="inline-flex items-center gap-1 font-medium ${(fila147?.estado === "observada") ? `text-alerta` : `text-granate-700`} hover:underline">
                    ${(fila147?.estado === "observada") ? `<i data-lucide="wrench" class="w-4 h-4"></i> Corregir` : `<i data-lucide="pencil" class="w-4 h-4"></i> Editar`}
                  </a>
                </div>
              </td>
            </tr>
            ${((fila147?.estado === "observada") && (truth(fila147?.comentario_revision))) ? `

            <tr x-show="filtro==='todas' || filtro==='observada'" class="bg-alerta/5">
              <td colspan="5" class="px-5 pb-3 pt-0">
                <div class="flex items-start gap-2.5 rounded-lg border border-alerta/30 bg-white p-3">
                  <i data-lucide="message-square-warning" class="w-4 h-4 text-alerta shrink-0 mt-0.5"></i>
                  <div class="min-w-0 flex-1">
                    <p class="text-xs font-semibold text-alerta">Observación de la universidad</p>
                    <p class="text-sm text-slate-700 mt-0.5">${texto(fila147?.comentario_revision)}</p>
                  </div>
                  <a href="${texto(url({...s, c: fila147}, "empresas:editar", fila147?.id))}"
                     class="shrink-0 inline-flex items-center gap-1.5 rounded-lg bg-alerta px-3 py-1.5 text-xs font-medium text-white hover:opacity-90">
                    <i data-lucide="wrench" class="w-3.5 h-3.5"></i> Corregir y reenviar
                  </a>
                </div>
              </td>
            </tr>
            ` : ``}
            `)}
          </tbody>
        </table>
      </div>


      <ul class="md:hidden divide-y divide-slate-100">
        ${repetir(s.convocatorias, (fila207, j207) => `
        <li data-estado="${texto(fila207?.estado)}" x-show="filtro==='todas' || filtro===$el.dataset.estado"
            class="p-4 ${(fila207?.estado === "observada") ? `bg-alerta/5` : ``}">
          <div class="flex items-start justify-between gap-3">
            <div class="min-w-0">
              <p class="font-semibold text-slate-800">${texto(fila207?.titulo)}</p>
              <p class="text-xs text-slate-500 mt-0.5">${texto(fila207?.get_tipo_display)}</p>
            </div>
            ${v_empresas_estado_badge({...s, c: fila207, estado: fila207?.estado, label: fila207?.get_estado_display})}
          </div>
          <div class="mt-3">${v_convocatorias_transparencia({...s, c: fila207, et: fila207?.etiqueta_transparencia, pct: fila207?.transparencia_pct, variant: "bar"})}</div>
          ${(truth(fila207?.faltan_transp)) ? `
          <a href="${texto(url({...s, c: fila207}, "empresas:editar", fila207?.id))}" class="mt-1.5 flex items-center gap-1 text-xs text-slate-500 hover:text-granate-700">
            <i data-lucide="arrow-up-circle" class="w-3.5 h-3.5"></i> +${texto(fila207?.faltan_transp?.[0]?.puntos)}% si agregas ${texto(lower(fila207?.faltan_transp?.[0]?.etiqueta))}
          </a>
          ` : ``}
          ${((fila207?.estado === "observada") && (truth(fila207?.comentario_revision))) ? `
          <div class="mt-3 flex items-start gap-2 rounded-lg border border-alerta/30 bg-white p-3">
            <i data-lucide="message-square-warning" class="w-4 h-4 text-alerta shrink-0 mt-0.5"></i>
            <div class="min-w-0">
              <p class="text-xs font-semibold text-alerta">Observación de la universidad</p>
              <p class="text-sm text-slate-700 mt-0.5">${texto(fila207?.comentario_revision)}</p>
            </div>
          </div>
          ` : ``}
          <div class="mt-3 flex items-center justify-between text-sm">
            ${v_empresas_fecha_limite({...s, c: fila207, fecha: fila207?.fecha_limite, dias: fila207?.dias_restantes})}
            <div class="flex items-center gap-3">
              <a href="${texto(url({...s, c: fila207}, "convocatorias:detalle", fila207?.id))}" class="text-slate-400 hover:text-granate-700" aria-label="Ver detalle de ${texto(fila207?.titulo)}"><i data-lucide="eye" class="w-4 h-4"></i></a>
              <a href="${texto(url({...s, c: fila207}, "empresas:editar", fila207?.id))}"
                 class="inline-flex items-center gap-1 font-medium ${(fila207?.estado === "observada") ? `text-alerta` : `text-granate-700`} hover:underline">
                ${(fila207?.estado === "observada") ? `<i data-lucide="wrench" class="w-4 h-4"></i> Corregir y reenviar` : `<i data-lucide="pencil" class="w-4 h-4"></i> Editar`}
              </a>
            </div>
          </div>
        </li>
        `)}
      </ul>

      ` : `

      <div class="p-10 text-center">
        <div class="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-granate-50 text-granate-700">
          <i data-lucide="megaphone" class="w-6 h-6"></i>
        </div>
        <p class="mt-3 font-medium text-slate-700">Aún no publicas convocatorias</p>
        <p class="mt-1 text-sm text-slate-500">Crea tu primera oferta para llegar a egresados de la UNSA.</p>
        <a href="${texto(url({...s}, "empresas:publicar"))}"
           class="mt-4 inline-flex items-center gap-2 rounded-lg bg-granate-700 px-5 py-2.5 text-sm font-medium text-white hover:bg-granate-800">
          <i data-lucide="plus" class="w-4 h-4"></i> Publicar convocatoria
        </a>
      </div>
      `}
    </div>


    <div class="space-y-6">
      <div class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <h3 class="flex items-center gap-2 font-semibold text-slate-800">
          <i data-lucide="building-2" class="w-4 h-4 text-granate-700"></i> Estado de tu empresa
        </h3>
        <p class="text-sm text-slate-500 mt-2">Estado: <strong class="text-slate-700">${texto(s.empresa?.get_estado_display)}</strong></p>
        ${(s.completitud?.pct < 100) ? `
        <div class="mt-4">
          <div class="flex items-center justify-between text-xs">
            <span class="text-slate-500">Perfil completo</span>
            <span class="font-semibold text-slate-700">${texto(s.completitud?.pct)}%</span>
          </div>
          <div class="mt-1 h-1.5 rounded-full bg-slate-100 overflow-hidden">
            <div class="h-full rounded-full bg-granate-700" style="width: ${texto(s.completitud?.pct)}%"></div>
          </div>
        </div>
        <ul class="mt-3 space-y-1.5 text-sm">
          ${repetir(s.completitud?.items, (fila279, j279) => `${(!truth(fila279?.ok)) ? `
          <li class="flex items-center gap-2 text-slate-500">
            <i data-lucide="circle" class="w-4 h-4 shrink-0 text-slate-300"></i> Falta: ${texto(lower(fila279?.label))}
          </li>
          ` : ``}`)}
        </ul>
        <a href="${texto(url({...s}, "empresas:editar_perfil"))}"
           class="mt-3 inline-flex items-center gap-1.5 text-sm font-medium text-granate-700 hover:underline">
          <i data-lucide="user-round-pen" class="w-4 h-4"></i> Completar perfil
        </a>
        ` : `
        <p class="mt-3 flex items-center gap-2 text-sm text-exito"><i data-lucide="check-circle-2" class="w-4 h-4"></i> Perfil completo</p>
        `}
      </div>

      <div class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <h3 class="flex items-center gap-2 font-semibold text-slate-800">
          <i data-lucide="sparkles" class="w-4 h-4 text-granate-700"></i> Transparencia y visibilidad
        </h3>
        ${(truth(s.transparencia_resumen)) ? `
        <div class="mt-3 flex items-baseline gap-2">
          <span class="text-2xl font-bold text-granate-700">${texto(s.transparencia_resumen?.promedio)}%</span>
          <span class="text-xs text-slate-500">promedio · ${texto(s.transparencia_resumen?.total)} convocatoria${texto(pluralize(s.transparencia_resumen?.total))}</span>
        </div>
        <p class="mt-2 text-xs text-slate-500">Qué te falta para subir tu % y llegar a más egresados:</p>
        <ul class="mt-3 space-y-2 text-sm">
          ${repetir(s.transparencia_resumen?.criterios, (fila301, j301) => `
          <li class="flex items-start gap-2">
            ${(fila301?.falta === 0) ? `
            <i data-lucide="check" class="w-4 h-4 text-exito shrink-0 mt-0.5"></i>
            <span class="text-slate-600">${texto(fila301?.etiqueta)}</span>
            ` : `
            <i data-lucide="alert-circle" class="w-4 h-4 text-alerta shrink-0 mt-0.5"></i>
            <span class="text-slate-600">${texto(fila301?.etiqueta)} <span class="text-slate-500">· falta en ${texto(fila301?.falta)} de ${texto(fila301?.total)}</span></span>
            `}
          </li>
          `)}
        </ul>
        ` : `
        <ul class="mt-3 space-y-2 text-sm text-slate-600">
          <li class="flex items-start gap-2"><i data-lucide="dot" class="w-4 h-4 text-granate-700 shrink-0 mt-0.5"></i> Publica la banda salarial para aumentar tu transparencia.</li>
          <li class="flex items-start gap-2"><i data-lucide="dot" class="w-4 h-4 text-granate-700 shrink-0 mt-0.5"></i> Completa descripción, beneficios y vacantes.</li>
          <li class="flex items-start gap-2"><i data-lucide="dot" class="w-4 h-4 text-granate-700 shrink-0 mt-0.5"></i> Indica si es abierta a personas con discapacidad.</li>
        </ul>
        `}
        <a href="${texto(url({...s}, "core:como_funciona"))}"
           class="mt-4 inline-flex w-full items-center justify-center gap-2 rounded-lg border border-granate-700 px-4 py-2 text-sm font-medium text-granate-700 hover:bg-granate-50">
          Conoce nuestra guía de publicación
        </a>
      </div>


      <div class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">
        <div class="flex items-center justify-between gap-2 p-5 pb-3">
          <h3 class="flex items-center gap-2 font-semibold text-slate-800">
            <i data-lucide="landmark" class="w-4 h-4 text-granate-700"></i> Mensajes institucionales
          </h3>
          ${(truth(s.notificaciones_no_leidas)) ? `
          <span class="inline-flex items-center justify-center rounded-full bg-granate-50 text-granate-700 text-xs font-semibold h-5 min-w-5 px-1.5">${texto(s.notificaciones_no_leidas)}</span>
          ` : ``}
        </div>
        <ul class="divide-y divide-slate-100 border-t border-slate-100">
          ${repetir(slice(s.notificaciones_recientes, ":4"), (fila333, j333) => `
          <li class="${(!truth(fila333?.leido)) ? `bg-granate-50/40` : ``}">
            ${(truth(fila333?.url)) ? `
            <a href="${texto(fila333?.url)}" class="flex items-start gap-3 px-5 py-3 hover:bg-slate-50">${v_notificaciones_fila({...s, n: fila333, n: fila333})}</a>
            ` : `
            <div class="flex items-start gap-3 px-5 py-3">${v_notificaciones_fila({...s, n: fila333, n: fila333})}</div>
            `}
          </li>
          `, `
          <li class="px-5 py-8 text-center">
            <i data-lucide="inbox" class="w-6 h-6 mx-auto text-slate-300"></i>
            <p class="mt-2 text-sm text-slate-500">Sin mensajes por ahora</p>
            <p class="text-xs text-slate-400">Aquí verás avisos y observaciones de la universidad.</p>
          </li>
          `)}
        </ul>
        <a href="${texto(url({...s}, "notificaciones:lista"))}"
           class="block px-5 py-3 text-center text-sm font-medium text-granate-700 hover:bg-slate-50 border-t border-slate-100">
          Ver todos los mensajes
        </a>
      </div>
    </div>
  </div>


  ${(!truth(s.convocatorias)) ? `
  <div class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
    <h3 class="flex items-center gap-2 font-semibold text-slate-800">
      <i data-lucide="map" class="w-4 h-4 text-granate-700"></i> Guía rápida para publicar
    </h3>
    <ol class="mt-4 grid gap-4 sm:grid-cols-3">
      <li class="flex items-start gap-3">
        <span class="h-8 w-8 shrink-0 rounded-full bg-granate-50 text-granate-700 grid place-items-center text-sm font-semibold">1</span>
        <div><p class="text-sm font-medium text-slate-700">Describe la oportunidad</p><p class="text-xs text-slate-500 mt-0.5">Tipo, título, modalidad y carreras objetivo.</p></div>
      </li>
      <li class="flex items-start gap-3">
        <span class="h-8 w-8 shrink-0 rounded-full bg-granate-50 text-granate-700 grid place-items-center text-sm font-semibold">2</span>
        <div><p class="text-sm font-medium text-slate-700">Suma transparencia</p><p class="text-xs text-slate-500 mt-0.5">Banda salarial, beneficios y vacantes.</p></div>
      </li>
      <li class="flex items-start gap-3">
        <span class="h-8 w-8 shrink-0 rounded-full bg-granate-50 text-granate-700 grid place-items-center text-sm font-semibold">3</span>
        <div><p class="text-sm font-medium text-slate-700">Envía a revisión</p><p class="text-xs text-slate-500 mt-0.5">La universidad valida y difunde por carrera.</p></div>
      </li>
    </ol>
  </div>
  ` : ``}
  </div><!-- /x-data filtro -->
  `}
</div>`;
}

// empresas/editar_perfil.html · dashboard_content
export function v_empresas_editar_perfil_dashboard_content(s) {
  return `<style>
  /* Inputs modernos, solo dentro de este formulario (no toca el resto del sitio) */
  .form-pro .campo label { display:block; font-size:.8rem; font-weight:600; color:#475569; margin-bottom:.45rem; letter-spacing:.01em; }
  .form-pro .campo input:not([type="checkbox"]):not([type="radio"]),
  .form-pro .campo select,
  .form-pro .campo textarea {
    width:100%; margin-top:0; background:#FAFAFA; border:1px solid #E6E8EE; border-radius:.75rem;
    padding:.7rem .9rem; min-height:2.875rem; font-size:.9rem; color:#0f172a;
    transition: border-color .15s, box-shadow .15s, background .15s;
  }
  .form-pro .campo textarea { min-height:auto; line-height:1.55; }
  .form-pro .campo input:not([type="checkbox"]):not([type="radio"])::placeholder,
  .form-pro .campo textarea::placeholder { color:#94a3b8; }
  .form-pro .campo input:not([type="checkbox"]):not([type="radio"]):hover,
  .form-pro .campo select:hover, .form-pro .campo textarea:hover { border-color:#cbd5e1; }
  .form-pro .campo input:focus, .form-pro .campo select:focus, .form-pro .campo textarea:focus {
    outline:none; background:#fff; border-color:#7A1F2C; box-shadow:0 0 0 4px rgba(122,31,44,.10);
  }
</style>

<section class="mx-auto max-w-5xl">

  <div class="mb-6">
    <a href="${texto(url({...s}, "empresas:dashboard"))}" class="inline-flex items-center gap-1.5 text-sm text-slate-500 hover:text-granate-700">
      <i data-lucide="arrow-left" class="w-4 h-4"></i> Volver al panel
    </a>
    <h1 class="mt-4 text-2xl sm:text-3xl font-bold tracking-tight text-slate-900">Perfil de empresa</h1>
    <p class="mt-1.5 text-sm text-slate-500">Datos públicos que ven los egresados. Un perfil completo genera más confianza.</p>
  </div>


  <div class="mb-6 rounded-2xl border border-slate-200/80 bg-white p-4 sm:p-5 shadow-sm">
    <div class="flex items-center justify-between gap-3">
      <span class="text-sm font-medium text-slate-700">Perfil completo</span>
      <span class="text-sm font-bold ${(s.completitud?.pct === 100) ? `text-exito` : `text-granate-700`}">${texto(s.completitud?.pct)}%</span>
    </div>
    <div class="mt-2 h-2 rounded-full bg-slate-100 overflow-hidden">
      <div class="h-full rounded-full ${(s.completitud?.pct === 100) ? `bg-exito` : `bg-granate-600`} transition-all duration-500"
           style="width: ${texto(s.completitud?.pct)}%"></div>
    </div>
  </div>

  <form data-accion="perfil-empresa" method="post" enctype="multipart/form-data" class="form-pro space-y-6" novalidate>

    ${(truth(s.form?.non_field_errors)) ? `
    <div class="rounded-xl border border-peligro/30 bg-peligro/5 p-4 text-sm text-peligro">${marca(s.form?.non_field_errors)}</div>
    ` : ``}


    <fieldset class="rounded-2xl border border-slate-200/80 bg-white p-6 sm:p-8 shadow-sm">
      <legend class="float-none w-full mb-6">
        <div class="flex items-center gap-3">
          <span class="grid h-9 w-9 place-items-center rounded-xl bg-granate-50 text-granate-700"><i data-lucide="image" class="w-5 h-5"></i></span>
          <div>
            <h2 class="text-lg font-bold text-slate-900 leading-tight">Identidad visual</h2>
            <p class="text-sm text-slate-500">Sube tu logo y banner; se guardan en CONECTA UNSA y los verán los egresados.</p>
          </div>
        </div>
      </legend>

      <div class="grid gap-6 sm:grid-cols-2">

        <div data-imagen="${texto(imagen(s.empresa?.logo_src))}" x-data="{ preview: $el.dataset.imagen }">
          <span class="block text-xs font-semibold text-slate-600 mb-2">Logo</span>
          <div class="flex items-center gap-4">
            <span class="h-16 w-16 shrink-0 rounded-2xl border border-slate-200 bg-slate-50 grid place-items-center overflow-hidden">
              <template x-if="preview"><img :src="preview" alt="Vista previa del logo" class="h-full w-full object-cover"></template>
              <template x-if="!preview"><i data-lucide="image" class="w-6 h-6 text-slate-300"></i></template>
            </span>
            <label class="cursor-pointer inline-flex items-center gap-2 rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm font-medium text-slate-600 hover:bg-slate-50 transition">
              <i data-lucide="upload" class="w-4 h-4"></i> Subir imagen
              <input type="file" name="${marca(s.form?.logo_img?.html_name)}" accept="image/*" class="sr-only"
                     @change="const f=$event.target.files[0]; if(f) preview=URL.createObjectURL(f)">
            </label>
          </div>
          <p class="mt-2.5 text-xs text-slate-400">PNG, JPG o SVG · cuadrado, mín. 200×200 px.</p>
          ${marca(s.form?.logo_img?.errors)}
        </div>


        <div data-imagen="${texto(imagen(s.empresa?.banner_src))}" x-data="{ preview: $el.dataset.imagen }">
          <span class="block text-xs font-semibold text-slate-600 mb-2">Banner</span>
          <span class="block h-20 w-full rounded-2xl border border-slate-200 bg-slate-50 grid place-items-center overflow-hidden">
            <template x-if="preview"><img :src="preview" alt="Vista previa del banner" class="h-full w-full object-cover"></template>
            <template x-if="!preview"><i data-lucide="image" class="w-6 h-6 text-slate-300"></i></template>
          </span>
          <label class="cursor-pointer mt-2.5 inline-flex items-center gap-2 rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm font-medium text-slate-600 hover:bg-slate-50 transition">
            <i data-lucide="upload" class="w-4 h-4"></i> Subir imagen
            <input type="file" name="${marca(s.form?.banner_img?.html_name)}" accept="image/*" class="sr-only"
                   @change="const f=$event.target.files[0]; if(f) preview=URL.createObjectURL(f)">
          </label>
          <p class="mt-2.5 text-xs text-slate-400">PNG o JPG · apaisado, recomendado 1200×300 px.</p>
          ${marca(s.form?.banner_img?.errors)}
        </div>
      </div>
    <div class="mt-4 flex flex-wrap gap-5">
      <label><input type="checkbox" name="quitar_logo"> Quitar logo actual</label>
      <label><input type="checkbox" name="quitar_banner"> Quitar banner actual</label>
    </div>
    </fieldset>


    <fieldset class="rounded-2xl border border-slate-200/80 bg-white p-6 sm:p-8 shadow-sm">
      <legend class="float-none w-full mb-6">
        <div class="flex flex-wrap items-start justify-between gap-3 sm:flex-nowrap">
          <div class="flex items-center gap-3">
            <span class="grid h-9 w-9 place-items-center rounded-xl bg-granate-50 text-granate-700"><i data-lucide="building-2" class="w-5 h-5"></i></span>
            <div>
              <h2 class="text-lg font-bold text-slate-900 leading-tight">Información de la empresa</h2>
              <p class="text-sm text-slate-500">Estos datos aparecen en tu perfil público.</p>
            </div>
          </div>
          <span class="shrink-0 mt-1 rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-500">RUC ${texto(s.empresa?.ruc)} · no editable</span>
        </div>
      </legend>

      <div class="grid gap-x-6 gap-y-5 sm:grid-cols-2">
        ${repetir(s.form, (fila54, j54) => `
        ${(!contiene("logo_img,banner_img,logo_url,banner_url", fila54?.name)) ? `
        <div class="campo ${((fila54?.name === "descripcion") || (fila54?.name === "direccion")) ? `sm:col-span-2` : ``}">
          <label for="${texto(fila54?.id_for_label)}">${texto(fila54?.label)}</label>
          ${marca(fila54)}
          ${(truth(fila54?.help_text)) ? `<p class="mt-1 text-xs text-slate-400">${texto(fila54?.help_text)}</p>` : ``}
          ${marca(fila54?.errors)}
        </div>
        ` : ``}
        `)}
      </div>
    </fieldset>


    <div class="flex flex-col-reverse sm:flex-row sm:items-center sm:justify-end gap-3">
      <a href="${texto(url({...s}, "empresas:dashboard"))}"
         class="inline-flex items-center justify-center rounded-xl px-5 py-3 text-sm font-medium text-slate-500 hover:text-slate-800 hover:bg-slate-100">
        Cancelar
      </a>
      <button type="submit"
              class="inline-flex items-center justify-center gap-2 rounded-xl bg-granate-700 px-9 py-3 text-sm font-semibold text-white shadow-sm hover:bg-granate-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-granate-700 focus-visible:ring-offset-2 transition">
        <i data-lucide="save" class="w-4 h-4"></i> Guardar cambios
      </button>
    </div>
  </form>
</section>`;
}

// empresas/dashboard.html · topbar_actions
export function v_empresas_dashboard_topbar_actions(s) {
  return `${(truth(s.empresa?.verificada)) ? `
    <span class="hidden sm:inline-flex items-center gap-1.5 text-xs rounded-full bg-exito/10 text-exito px-2.5 py-1 font-medium">
      <i data-lucide="badge-check" class="w-3.5 h-3.5"></i> Verificada
    </span>
  ` : ``}
  ${(truth(s.empresa?.puede_publicar)) ? `
    <a href="${texto(url({...s}, "empresas:publicar"))}"
       class="inline-flex items-center gap-2 rounded-lg bg-granate-700 px-4 py-2 text-sm font-medium text-white hover:bg-granate-800">
      <i data-lucide="plus" class="w-4 h-4"></i> Publicar
    </a>
  ` : ``}`;
}

// convocatorias/_form.html
export function v_convocatorias_form(s) {
  return `<style>
  /* Inputs modernos, solo dentro de este formulario (no toca el resto del sitio) */
  .form-pro .campo label { display:block; font-size:.8rem; font-weight:600; color:#475569; margin-bottom:.45rem; letter-spacing:.01em; }
  .form-pro .campo input:not([type="checkbox"]):not([type="radio"]),
  .form-pro .campo select,
  .form-pro .campo textarea {
    width:100%; margin-top:0; background:#FAFAFA; border:1px solid #E6E8EE; border-radius:.75rem;
    padding:.7rem .9rem; min-height:2.875rem; font-size:.9rem; color:#0f172a;
    transition: border-color .15s, box-shadow .15s, background .15s;
  }
  .form-pro .campo textarea { min-height:auto; line-height:1.55; }
  .form-pro .campo input:not([type="checkbox"]):not([type="radio"])::placeholder,
  .form-pro .campo textarea::placeholder { color:#94a3b8; }
  .form-pro .campo input:not([type="checkbox"]):not([type="radio"]):hover,
  .form-pro .campo select:hover, .form-pro .campo textarea:hover { border-color:#cbd5e1; }
  .form-pro .campo input:focus, .form-pro .campo select:focus, .form-pro .campo textarea:focus {
    outline:none; background:#fff; border-color:#7A1F2C; box-shadow:0 0 0 4px rgba(122,31,44,.10);
  }
  /* Fila de checkbox tipo "switch sutil" */
  .form-pro .check-row { display:flex; align-items:flex-start; gap:.65rem; padding:.75rem .9rem;
    border:1px solid #EDEFF3; border-radius:.75rem; background:#FAFAFA; transition:border-color .15s, background .15s; }
  .form-pro .check-row:hover { border-color:#e2e8f0; background:#fff; }
  /* Control segmentado Sí / No / No especificar (tri-estado) */
  .form-pro .seg-tri { display:flex; width:100%; gap:.25rem; padding:.25rem; border-radius:.75rem;
    background:#F1F3F7; border:1px solid #E6E8EE; }
  .form-pro .seg-tri button { flex:1; display:inline-flex; align-items:center; justify-content:center; gap:.35rem;
    min-height:2.25rem; padding:.4rem .5rem; border-radius:.55rem; font-size:.85rem; font-weight:500;
    color:#64748b; transition:background .15s, color .15s, box-shadow .15s; }
  .form-pro .seg-tri button:hover { color:#0f172a; }
  .form-pro .seg-tri button.seg-on { background:#fff; color:#7A1F2C; font-weight:600;
    box-shadow:0 1px 2px rgba(15,23,42,.10); }
</style>


<div class="form-pro space-y-6">
  ${(truth(s.form?.non_field_errors)) ? `
  <div class="rounded-xl border border-peligro/30 bg-peligro/5 p-4 text-sm text-peligro">${marca(s.form?.non_field_errors)}</div>
  ` : ``}


  <fieldset class="rounded-2xl border border-slate-200/80 bg-white p-6 sm:p-8 shadow-sm">
    <legend class="float-none w-full mb-6">
      <div class="flex items-center gap-3">
        <span class="grid h-9 w-9 place-items-center rounded-xl bg-granate-700 text-white text-sm font-bold">1</span>
        <div>
          <h2 class="text-lg font-bold text-slate-900 leading-tight">Datos esenciales</h2>
          <p class="text-sm text-slate-500">Lo mínimo para publicar: tipo, puesto y cómo postular.</p>
        </div>
      </div>
    </legend>

    <div class="grid gap-x-6 gap-y-5 sm:grid-cols-2">
      <div class="campo sm:col-span-2"><label for="${texto(s.form?.tipo?.id_for_label)}">Tipo de convocatoria <span class="text-peligro">*</span></label>
        <select name="tipo" id="${texto(s.form?.tipo?.id_for_label)}" x-model="tipo">
          ${repetir(s.form?.tipo?.field?.choices, (fila21, j21) => `
          <option value="${texto(fila21[0])}" ${(s.form?.tipo?.value === fila21[0]) ? `selected` : ``}>${texto(fila21[1])}</option>
          `)}
        </select>${marca(s.form?.tipo?.errors)}
      </div>
      ${repetir(s.form, (fila35, j35) => `${(contiene("titulo,modalidad,ubicacion,duracion_estimada,fecha_limite,medio_postulacion,email_contacto", fila35?.name)) ? `
      <div class="campo">
        <label for="${texto(fila35?.id_for_label)}">${texto(fila35?.label)} <span class="text-peligro">*</span></label>
        ${marca(fila35)}
        ${(truth(fila35?.help_text)) ? `<p class="mt-1 text-xs text-slate-500">${texto(fila35?.help_text)}</p>` : ``}
        ${marca(fila35?.errors)}
      </div>
      ` : ``}`)}
      ${repetir(s.form, (fila55, j55) => `${(fila55?.name === "descripcion") ? `
      <div class="campo sm:col-span-2"><label for="${texto(fila55?.id_for_label)}">${texto(fila55?.label)} <span class="text-peligro">*</span></label>${marca(fila55)}${marca(fila55?.errors)}</div>
      ` : ``}`)}


      <div class="sm:col-span-2" x-data="{ q: '' }">
        <span class="block text-xs font-semibold text-slate-600 mb-2">${texto(s.form?.carreras_objetivo?.label)}
          <span class="font-normal text-slate-400">· puedes elegir varias</span></span>
        <div class="rounded-xl border border-slate-200 bg-white overflow-hidden">
          <div class="relative border-b border-slate-100">
            <i data-lucide="search" class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400"></i>
            <input type="text" x-model="q" placeholder="Buscar carrera…"
                   class="w-full border-0 bg-white pl-9 pr-3 py-2.5 text-sm text-slate-700 placeholder:text-slate-400 focus:outline-none">
          </div>
          <div class="max-h-56 overflow-y-auto p-1.5">
            ${repetir(s.form?.carreras_objetivo, (fila72, j72) => `
            <label data-carrera="${texto(lower(fila72?.choice_label))}" x-show="$el.dataset.carrera.includes(q.toLowerCase().trim())"
                   class="flex items-center gap-2.5 rounded-lg px-2.5 py-2 text-sm text-slate-700 hover:bg-slate-50 cursor-pointer">
              ${marca(fila72?.control)} <span>${texto(fila72?.choice_label)}</span>
            </label>
            `)}
          </div>
        </div>
        ${marca(s.form?.carreras_objetivo?.errors)}
      </div>
    </div>

    <label class="check-row mt-5 text-sm cursor-pointer">${marca(s.form?.no_discriminacion)}
      <span class="text-slate-600">${texto(s.form?.no_discriminacion?.label)} <span class="text-peligro">*</span> <span class="text-slate-400">(Ley 26772)</span></span></label>
    ${marca(s.form?.no_discriminacion?.errors)}

    <p class="mt-4 text-xs text-slate-500">Los campos con <span class="text-peligro font-semibold">*</span> son obligatorios para publicar.</p>
  </fieldset>


  <fieldset class="rounded-2xl border border-slate-200/80 bg-white p-6 sm:p-8 shadow-sm">
    <legend class="float-none w-full mb-6">
      <div class="flex items-center gap-3">
        <span class="grid h-9 w-9 place-items-center rounded-xl bg-granate-700 text-white text-sm font-bold">2</span>
        <div>
          <h2 class="text-lg font-bold text-slate-900 leading-tight">Según el tipo</h2>
          <p class="text-sm text-slate-500" x-text="ayudaTipo()"></p>
        </div>
      </div>
    </legend>


    <div x-show="!tipo" class="flex items-center gap-3 rounded-xl border border-dashed border-slate-300 bg-slate-50/60 p-4 text-sm text-slate-500">
      <i data-lucide="list-checks" class="w-5 h-5 shrink-0 text-slate-400"></i>
      Elige un <span class="font-medium text-slate-600">tipo de convocatoria</span> arriba para ver los campos que aplican.
    </div>

    <div class="grid gap-x-6 gap-y-5 sm:grid-cols-2" x-show="tipo" x-cloak>

      <div class="campo" x-show="tipo && tipo !== 'voluntariado'">
        <label for="${texto(s.form?.subvencion_remuneracion?.id_for_label)}">${texto(s.form?.subvencion_remuneracion?.label)}</label>
        ${marca(s.form?.subvencion_remuneracion)}${marca(s.form?.subvencion_remuneracion?.errors)}
      </div>
      <div class="campo" x-show="tipo && tipo !== 'voluntariado' && tipo !== 'beca'">
        <label for="${texto(s.form?.jornada_horas?.id_for_label)}">${texto(s.form?.jornada_horas?.label)}</label>
        ${marca(s.form?.jornada_horas)}${marca(s.form?.jornada_horas?.errors)}
      </div>


      <div class="campo" x-show="['trainee','empleo','cas','consultoria'].includes(tipo)">
        <label for="${texto(s.form?.regimen?.id_for_label)}">${texto(s.form?.regimen?.label)}</label>
        ${marca(s.form?.regimen)}
        <datalist id="regimenes-list">
          <option value="Régimen privado (D.L. 728)"></option>
          <option value="Régimen CAS (D.L. 1057)"></option>
          <option value="Régimen público (D.L. 276)"></option>
          <option value="Régimen MYPE"></option>
          <option value="Locación de servicios (recibo por honorarios)"></option>
          <option value="Practicante (Ley 28518)"></option>
        </datalist>
        <p class="mt-1 text-xs text-slate-500">Elige una sugerencia o escribe el tuyo.</p>
        ${marca(s.form?.regimen?.errors)}
      </div>


      <div x-show="['practica_preprofesional','practica_profesional'].includes(tipo)">
        ${v_convocatorias_tri_estado({...s, field: s.form?.requiere_convenio})}
      </div>
      <div class="campo" x-show="tipo === 'practica_preprofesional'">
        <label for="${texto(s.form?.ciclo_minimo?.id_for_label)}">${texto(s.form?.ciclo_minimo?.label)}</label>
        ${marca(s.form?.ciclo_minimo)}${marca(s.form?.ciclo_minimo?.errors)}
      </div>
      <div class="campo" x-show="tipo === 'practica_profesional'">
        <label for="${texto(s.form?.tiempo_egreso_meses?.id_for_label)}">${texto(s.form?.tiempo_egreso_meses?.label)}</label>
        ${marca(s.form?.tiempo_egreso_meses)}${marca(s.form?.tiempo_egreso_meses?.errors)}
      </div>


      <div class="campo" x-show="tipo === 'cas'">
        <label for="${texto(s.form?.bases_url?.id_for_label)}">${texto(s.form?.bases_url?.label)}</label>
        ${marca(s.form?.bases_url)}${marca(s.form?.bases_url?.errors)}
      </div>
      <div class="campo sm:col-span-2" x-show="tipo === 'cas'">
        <label for="${texto(s.form?.cronograma?.id_for_label)}">${texto(s.form?.cronograma?.label)}</label>
        ${marca(s.form?.cronograma)}${marca(s.form?.cronograma?.errors)}
      </div>


      <div class="campo" x-show="tipo === 'beca'">
        <label for="${texto(s.form?.entidad_otorgante?.id_for_label)}">${texto(s.form?.entidad_otorgante?.label)}</label>
        ${marca(s.form?.entidad_otorgante)}${marca(s.form?.entidad_otorgante?.errors)}
      </div>


      <div x-show="['practica_preprofesional','practica_profesional','empleo','trainee'].includes(tipo)">
        ${v_convocatorias_tri_estado({...s, field: s.form?.incluye_seguro})}
      </div>

      <label class="campo check-row text-sm cursor-pointer self-end" x-show="['cas','consultoria'].includes(tipo)">
        ${marca(s.form?.no_vinculo)}<span class="text-slate-600">${texto(s.form?.no_vinculo?.label)}</span>
      </label>
    </div>

    <p class="mt-5 flex items-start gap-2 rounded-xl bg-info/5 p-3.5 text-xs text-slate-600" x-show="tipo === 'voluntariado'" x-cloak>
      <i data-lucide="info" class="w-4 h-4 text-info shrink-0 mt-0.5"></i>
      El voluntariado no admite remuneración por ley; deja los montos en blanco.
    </p>
  </fieldset>


  <fieldset class="rounded-2xl border border-slate-200/80 bg-white p-6 sm:p-8 shadow-sm">
    <legend class="float-none w-full mb-6">
      <div class="flex items-center gap-3">
        <span class="grid h-9 w-9 place-items-center rounded-xl bg-granate-700 text-white text-sm font-bold">3</span>
        <div>
          <h2 class="text-lg font-bold text-slate-900 leading-tight">Mejora tu transparencia</h2>
          <p class="text-sm text-slate-500">Opcional, pero sube tu % y te ayuda a llegar a más egresados.</p>
        </div>
      </div>
    </legend>

    <p class="text-xs text-slate-500 -mt-2 mb-5">El panel lateral muestra tu % de transparencia en vivo y qué factores te faltan.</p>

    <div class="grid gap-x-6 gap-y-5 sm:grid-cols-2">
      ${repetir(s.form, (fila175, j175) => `${(contiene("banda_salarial_min,banda_salarial_max,vacantes", fila175?.name)) ? `
      <div class="campo">
        <label for="${texto(fila175?.id_for_label)}">${texto(fila175?.label)} <span class="text-xs font-normal text-slate-400">· opcional</span></label>
        ${marca(fila175)}
        ${(truth(fila175?.help_text)) ? `<p class="mt-1 text-xs text-slate-500">${texto(fila175?.help_text)}</p>` : ``}
        ${marca(fila175?.errors)}
      </div>
      ` : ``}`)}
      ${repetir(s.form, (fila195, j195) => `${(contiene("beneficios", fila195?.name)) ? `
      <div class="campo sm:col-span-2"><label for="${texto(fila195?.id_for_label)}">${texto(fila195?.label)}</label>${marca(fila195)}${marca(fila195?.errors)}</div>
      ` : ``}`)}
    </div>

    <div class="mt-5 grid gap-3 sm:grid-cols-2">
      <label class="check-row text-sm cursor-pointer">${marca(s.form?.salario_confidencial)}
        <span class="text-slate-600">${texto(s.form?.salario_confidencial?.label)} <span class="text-slate-400">(oculta la banda y baja tu transparencia)</span></span></label>
      <label class="check-row text-sm cursor-pointer">${marca(s.form?.discapacidad)}
        <span class="text-slate-600">${texto(s.form?.discapacidad?.label)}</span></label>
    </div>
  </fieldset>
</div>`;
}

// empresas/publicar.html · dashboard_content
export function v_empresas_publicar_dashboard_content(s) {
  return `<section class="mx-auto max-w-6xl">

  <div class="mb-7">
    <a href="${texto(url({...s}, "empresas:dashboard"))}" class="inline-flex items-center gap-1.5 text-sm text-slate-500 hover:text-granate-700">
      <i data-lucide="arrow-left" class="w-4 h-4"></i> Volver al panel
    </a>
    <h1 class="mt-4 text-2xl sm:text-3xl font-bold tracking-tight text-slate-900">Publicar convocatoria</h1>
    <p class="mt-1.5 text-sm text-slate-500">
      Completa los datos y envíala a revisión. Publicas como
      <span class="font-medium text-slate-700">${texto(s.empresa?.razon_social)}</span>.
    </p>
  </div>

  <form data-accion="guardar-convocatoria" method="post" novalidate
        x-data="formConvocatoria()" @input="programarEvaluacion($event.target.name)">

    <div class="grid gap-6 lg:grid-cols-3 items-start">
      <div class="lg:col-span-2 min-w-0">
        ${v_convocatorias_form({...s})}
      </div>
      ${v_convocatorias_panel_transparencia({...s})}
    </div>


    <div class="mt-7 flex flex-col-reverse sm:flex-row sm:items-center sm:justify-end gap-3">
      <a href="${texto(url({...s}, "empresas:dashboard"))}"
         class="inline-flex items-center justify-center rounded-xl px-5 py-3 text-sm font-medium text-slate-500 hover:text-slate-800 hover:bg-slate-100">
        Cancelar
      </a>
      <button type="submit" :disabled="!listo"
              :title="faltan.length ? 'Falta completar: ' + faltan.join(', ') : ''"
              :class="!listo ? 'opacity-50 cursor-not-allowed' : 'hover:bg-granate-800'"
              class="inline-flex items-center justify-center gap-2 rounded-xl bg-granate-700 px-9 py-3 text-sm font-semibold text-white shadow-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-granate-700 focus-visible:ring-offset-2 transition">
        <i data-lucide="send" class="w-4 h-4"></i> Publicar convocatoria
      </button>
    </div>
  </form>
</section>`;
}

// empresas/editar.html · dashboard_content
export function v_empresas_editar_dashboard_content(s) {
  return `<section class="mx-auto max-w-6xl">

  <div class="mb-7">
    <a href="${texto(url({...s}, "empresas:dashboard"))}" class="inline-flex items-center gap-1.5 text-sm text-slate-500 hover:text-granate-700">
      <i data-lucide="arrow-left" class="w-4 h-4"></i> Volver al panel
    </a>
    <h1 class="mt-4 text-2xl sm:text-3xl font-bold tracking-tight text-slate-900">
      ${(truth(s.observada)) ? `Corregir convocatoria` : `Editar convocatoria`}
    </h1>
    <p class="mt-1.5 text-sm text-slate-500">${texto(s.conv?.titulo)}</p>
  </div>

  ${(truth(s.observada)) ? `

  <div class="mb-6 flex items-start gap-3 rounded-2xl border border-alerta/40 bg-alerta/5 p-5 shadow-sm">
    <span class="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-alerta/15 text-alerta">
      <i data-lucide="message-square-warning" class="w-5 h-5"></i>
    </span>
    <div class="min-w-0">
      <p class="font-semibold text-alerta">Requiere corrección</p>
      <p class="mt-1 text-sm text-slate-700">
        ${texto(s.conv?.comentario_revision)}
      </p>
      <p class="mt-2 text-xs text-slate-500">Corrige lo señalado y reenvía: volverá a revisión de la universidad.</p>
    </div>
  </div>
  ` : ``}

  <form data-accion="guardar-convocatoria" method="post" novalidate
        x-data="formConvocatoria()" data-convocatoria="${texto(s.conv.id)}"
        @input="programarEvaluacion($event.target.name)">

    <div class="grid gap-6 lg:grid-cols-3 items-start">
      <div class="lg:col-span-2 min-w-0">
        ${v_convocatorias_form({...s})}
      </div>
      ${v_convocatorias_panel_transparencia({...s})}
    </div>


    <div class="mt-7 flex flex-col-reverse sm:flex-row sm:items-center sm:justify-end gap-3">
      <a href="${texto(url({...s}, "empresas:dashboard"))}"
         class="inline-flex items-center justify-center rounded-xl px-5 py-3 text-sm font-medium text-slate-500 hover:text-slate-800 hover:bg-slate-100">
        Cancelar
      </a>
      <button type="submit" :disabled="!listo"
              :title="faltan.length ? 'Falta completar: ' + faltan.join(', ') : ''"
              :class="!listo ? 'opacity-50 cursor-not-allowed' : 'hover:bg-granate-800'"
              class="inline-flex items-center justify-center gap-2 rounded-xl bg-granate-700 px-9 py-3 text-sm font-semibold text-white shadow-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-granate-700 focus-visible:ring-offset-2 transition">
        <i data-lucide="refresh-cw" class="w-4 h-4"></i> ${(truth(s.observada)) ? `Corregir y reenviar` : `Guardar y reenviar`}
      </button>
    </div>
  </form>
</section>`;
}
