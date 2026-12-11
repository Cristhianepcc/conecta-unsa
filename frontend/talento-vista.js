import { decimalLocal, texto, marca, truth, url, imagen, repetir, predeterminado, first, upper, pluralize, date, urlencode, slice } from "./marcado.js";
import { v_convocatorias_oportunidad, v_convocatorias_transparencia } from "./componentes-vista.js";

// usuarios/completar_perfil.html · content
export function v_usuarios_completar_perfil_content(s) {
  return `<section class="max-w-md mx-auto px-4 py-12" x-data="perfilDni()">
  <h1 class="text-2xl font-bold text-granate-700">Completa tu perfil</h1>
  <p class="mt-2 text-sm text-slate-600">
    Es tu primer ingreso. Valida tu identidad con tu DNI y jalaremos tu carrera
    desde la base académica de la UNSA. <span class="text-slate-400">(Si tu DNI no
    está en el padrón de demostración, puedes autodeclarar tus datos.)</span>
  </p>

  <form data-accion="alta" method="post" class="mt-6 space-y-5">


    <!-- Modal de consentimiento (Eje 5 · Ley 29733): autorizar el uso de datos
         para el matching ANTES de entrar. Es obligatorio: no se cierra hasta
         aceptar los consentimientos obligatorios. -->
    <dialog x-show="consentAbierto" x-cloak open
            class="fixed inset-0 z-50 m-auto w-full max-w-md p-0"
            aria-modal="true" aria-labelledby="consent_titulo">
      <div class="absolute inset-0 bg-slate-900/50"></div>
      <div x-transition class="relative w-full max-w-md rounded-2xl bg-white p-6 shadow-xl">
        <div class="flex items-center gap-2 text-granate-700">
          <i data-lucide="shield-check" class="w-6 h-6"></i>
          <h2 id="consent_titulo" class="text-lg font-bold">Antes de empezar</h2>
        </div>
        <p class="mt-2 text-sm text-slate-600">
          Para ofrecerte oportunidades pertinentes necesitamos tu autorización. Puedes
          revisar nuestra
          <a href="${texto(url({...s}, "core:privacidad"))}" target="_blank" class="text-granate-700 underline">Política de Privacidad</a>.
        </p>

        <div class="mt-5 space-y-4">
          <label class="flex items-start gap-3 text-sm text-slate-700">
            <input type="checkbox" name="consentimiento_datos" x-model="cDatos"
                   class="mt-0.5 rounded border-slate-300 text-granate-700 focus:ring-granate-300">
            <span>Acepto el <strong>tratamiento de mis datos personales</strong> conforme a la
              Ley 29733. <span class="text-peligro">*</span></span>
          </label>
          <label class="flex items-start gap-3 text-sm text-slate-700">
            <input type="checkbox" name="consentimiento_matching" x-model="cMatching"
                   class="mt-0.5 rounded border-slate-300 text-granate-700 focus:ring-granate-300">
            <span>Autorizo el uso de mi <strong>carrera y credenciales para el matching
              inteligente</strong>. <span class="text-peligro">*</span></span>
          </label>
          <label class="flex items-start gap-3 text-sm text-slate-700">
            <input type="checkbox" name="consentimiento_credencial_publica"
                   class="mt-0.5 rounded border-slate-300 text-granate-700 focus:ring-granate-300">
            <span>Quiero activar mi <strong>credencial pública</strong>
              <span class="text-slate-400">(opcional; puedo cambiarlo luego)</span>.</span>
          </label>
        </div>

        <p class="mt-4 text-xs text-slate-400"><span class="text-peligro">*</span> Obligatorio para continuar.</p>

        <button type="button"
                @click="consentAbierto = false"
                :disabled="!(cDatos && cMatching)"
                :class="!(cDatos && cMatching) ? 'opacity-50 cursor-not-allowed' : 'hover:bg-granate-800'"
                class="mt-5 w-full rounded-lg bg-granate-700 py-3 font-medium text-white">
          Acepto y continuar
        </button>
      </div>
    </dialog>

    <!-- DNI con validación en tiempo real (Eje 2 · interoperabilidad) -->
    <div class="rounded-xl border border-slate-200 bg-slate-50 p-4">
      <label for="id_dni" class="block text-sm font-medium text-slate-700">Validar identidad con la UNSA</label>
      <div class="mt-2 relative">
        <input type="text" name="dni" id="id_dni"
               inputmode="numeric" pattern="[0-9]{8}" maxlength="8" autocomplete="off"
               x-model="dni" @input="alValidar()"
               placeholder="Ingresa tu DNI — validaremos tu carrera con la UNSA"
               aria-describedby="dni_estado"
               class="w-full rounded-lg border border-slate-300 px-3 py-2.5 pr-10 text-sm focus:outline-none focus:ring-2 focus:ring-granate-200 focus:border-granate-400">
        <span class="absolute right-3 top-1/2 -translate-y-1/2">
          <i x-show="estado === 'validando'" x-cloak data-lucide="loader-2" class="w-5 h-5 text-slate-400 animate-spin"></i>
          <i x-show="estado === 'validado'" x-cloak data-lucide="check-circle-2" class="w-5 h-5 text-exito"></i>
          <i x-show="estado === 'no_encontrado' || estado === 'formato'" x-cloak data-lucide="alert-circle" class="w-5 h-5 text-alerta"></i>
        </span>
      </div>

      <!-- Mensajes de estado -->
      <output id="dni_estado" class="block mt-2 text-xs" aria-live="polite">
        <span x-show="estado === ''" class="text-slate-400">Escribe los 8 dígitos de tu DNI.</span>
        <span x-show="estado === 'validando'" x-cloak class="text-slate-500">Validando con la base académica de la UNSA…</span>
        <template x-if="estado === 'validado'">
          <span class="text-exito font-medium">
            ✅ Validado con la UNSA · <span x-text="resultado.nombres"></span> · <span x-text="resultado.carrera"></span>
          </span>
        </template>
        <span x-show="estado === 'no_encontrado'" x-cloak class="text-alerta">
          ⚠️ DNI no encontrado en el padrón — puedes continuar autodeclarando tus datos.
        </span>
        <span x-show="estado === 'formato'" x-cloak class="text-alerta">
          ⚠️ El DNI debe tener 8 dígitos.
        </span>
        <span x-show="estado === 'error'" x-cloak class="text-peligro">No se pudo consultar el padrón. Intenta de nuevo.</span>
      </output>
    </div>

    <!-- Carrera y estado: se autocompletan y bloquean si el DNI valida -->
    <div class="campo">
      <label for="${texto(s.form?.carrera?.id_for_label)}">${texto(s.form?.carrera?.label)}
        <span x-show="estado === 'validado'" x-cloak class="ml-1 text-xs font-normal text-exito">· Dato institucional (solo lectura)</span>
      </label>
      ${marca(s.form?.carrera)}
      <p class="mt-1 text-xs text-slate-400">
        <i data-lucide="building-2" class="inline w-3 h-3 align-text-bottom"></i>
        Se completa automáticamente al validar tu DNI con la base académica de la UNSA.
      </p>
      ${repetir(s.form?.carrera?.errors, (fila12, j12) => `<p class="text-xs text-peligro mt-1">${texto(fila12)}</p>`)}
    </div>
    <div class="campo">
      <label for="${texto(s.form?.estado_academico?.id_for_label)}">${texto(s.form?.estado_academico?.label)}
        <span x-show="estado === 'validado'" x-cloak class="ml-1 text-xs font-normal text-exito">· Dato institucional (solo lectura)</span>
      </label>
      ${marca(s.form?.estado_academico)}
      <p class="mt-1 text-xs text-slate-400">
        <i data-lucide="building-2" class="inline w-3 h-3 align-text-bottom"></i>
        Dato académico provisto por la UNSA; si no validas tu DNI, puedes indicarlo manualmente.
      </p>
      ${repetir(s.form?.estado_academico?.errors, (fila24, j24) => `<p class="text-xs text-peligro mt-1">${texto(fila24)}</p>`)}
    </div>

    <!-- Recordatorio de los consentimientos aceptados (editable reabriendo el modal) -->
    <p class="text-xs text-slate-500">
      <i data-lucide="check-circle-2" class="inline w-3.5 h-3.5 text-exito align-text-bottom"></i>
      Consentimientos aceptados.
      <button type="button" @click="consentAbierto = true" class="text-granate-700 underline">Revisar</button>
    </p>
    ${repetir(s.form?.consentimiento?.errors, (fila30, j30) => `<p class="text-xs text-peligro">${texto(fila30)}</p>`)}
    ${repetir(s.form?.consentimiento_matching?.errors, (fila36, j36) => `<p class="text-xs text-peligro">${texto(fila36)}</p>`)}

    <button type="submit"
            class="w-full rounded-lg bg-granate-700 py-3 font-medium text-white hover:bg-granate-800">
      Activar mi perfil
    </button>
  </form>
</section>`;
}

// usuarios/dashboard.html · dashboard_content
export function v_usuarios_dashboard_dashboard_content(s) {
  return `<div class="max-w-screen-2xl space-y-6">

  <!-- ===== Header card ===== -->
  <section class="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-sm">
    <div class="flex flex-col lg:flex-row lg:items-center gap-5">
      <div class="flex items-center gap-4 min-w-0">
        <span class="h-14 w-14 shrink-0 rounded-2xl bg-granate-100 text-granate-700 grid place-items-center text-xl font-bold">
          ${texto(upper(first(predeterminado(s.request?.user?.get_full_name, s.request?.user?.email))))}
        </span>
        <div class="min-w-0">
          <h2 class="text-xl font-bold text-slate-800 truncate">Hola, ${texto(predeterminado(s.request?.user?.get_full_name, s.request?.user?.email))}</h2>
          <p class="text-sm text-slate-500 truncate">
            ${(truth(s.carrera?.nombre)) ? `${texto(s.carrera?.nombre)} · ${texto(s.talento?.estado_academico)}` : `Completa tu perfil`}
          </p>
        </div>
      </div>

      <!-- Métricas + progreso -->
      <div class="lg:ml-auto flex flex-col sm:flex-row items-stretch sm:items-center gap-4 lg:gap-6">
        <div class="flex items-center gap-6">
          <div class="text-center">
            <p class="text-2xl font-bold text-granate-700 leading-none">${texto(s.total)}</p>
            <p class="text-xs text-slate-500 mt-1">oportunidades</p>
          </div>
          <div class="h-10 w-px bg-slate-200 hidden sm:block"></div>
          <div class="min-w-[9rem]">
            <div class="flex items-center justify-between text-xs">
              <span class="text-slate-500">Perfil</span>
              <span class="font-semibold text-granate-700">${texto(s.completitud?.pct)}%</span>
            </div>
            <div class="mt-1 h-2 rounded-full bg-slate-100 overflow-hidden">
              <div class="h-full rounded-full bg-granate-600" style="width: ${texto(s.completitud?.pct)}%"></div>
            </div>
          </div>
        </div>
        <a href="${texto(url({...s}, "usuarios:perfil"))}"
           class="inline-flex items-center justify-center gap-2 rounded-xl bg-granate-700 px-4 py-2.5 text-sm font-semibold text-white hover:bg-granate-800 whitespace-nowrap">
          <i data-lucide="user-round-pen" class="w-4 h-4"></i> Completar perfil
        </a>
      </div>
    </div>
  </section>

  <!-- ===== Toolbar ===== -->
  <div class="flex flex-wrap items-center justify-between gap-3">
    <h3 class="text-lg font-bold text-slate-800">Convocatorias para ti</h3>
    <form data-accion="filtro-feed" method="get" class="flex items-center gap-2">
      ${(truth(s.tipo)) ? `<input type="hidden" name="tipo" value="${texto(s.tipo)}">` : ``}
      <label for="orden-convocatorias" class="text-xs text-slate-500">Ordenar</label>
      <select id="orden-convocatorias" name="orden" onchange="this.form.requestSubmit()"
              class="text-sm border border-slate-300 rounded-lg px-2 py-1.5 focus:outline-none focus:ring-2 focus:ring-granate-200">
        <option value="afinidad" ${(s.orden === "afinidad") ? `selected` : ``}>Afinidad</option>
        <option value="reciente" ${(s.orden === "reciente") ? `selected` : ``}>Más recientes</option>
        <option value="transparencia" ${(s.orden === "transparencia") ? `selected` : ``}>Transparencia</option>
      </select>
    </form>
  </div>

  ${(truth(s.tipos_presentes)) ? `
  <div class="flex flex-wrap gap-2 text-sm">
    <a href="${texto(s.ruta_filtros)}?orden=${texto(s.orden)}" class="rounded-full px-3 py-1 ${(!truth(s.tipo)) ? `bg-granate-700 text-white` : `bg-slate-100 text-slate-600 hover:bg-slate-200`}">Todas · ${texto(s.total)}</a>
    ${repetir(s.tipos_presentes, (fila54, j54) => `
    <a href="${texto(s.ruta_filtros)}?tipo=${texto(fila54?.value)}&orden=${texto(s.orden)}" class="rounded-full px-3 py-1 ${(s.tipo === fila54?.value) ? `bg-granate-700 text-white` : `bg-slate-100 text-slate-600 hover:bg-slate-200`}">${texto(fila54?.label)} · ${texto(fila54?.n)}</a>
    `)}
  </div>
  ` : ``}

  <!-- ===== Feed (2 columnas, foco principal) ===== -->
  <div class="grid gap-5 lg:grid-cols-2 2xl:grid-cols-3">
    ${repetir(s.items, (fila76, j76) => `
      ${v_convocatorias_oportunidad({...s, item: fila76, item: fila76, guardadas_ids: s.guardadas_ids})}
    `, `
      <div class="lg:col-span-2 2xl:col-span-3 rounded-2xl border border-dashed border-slate-300 p-12 text-center">
        <div class="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-granate-50 text-granate-700">
          <i data-lucide="search-x" class="w-6 h-6"></i>
        </div>
        <p class="mt-3 font-medium text-slate-700">No hay convocatorias${(truth(s.tipo)) ? ` de este tipo` : ``}</p>
        <p class="mt-1 text-sm text-slate-500">Ajusta tus preferencias o quita el filtro.</p>
        ${(truth(s.tipo)) ? `<a href="${texto(s.ruta_filtros)}?orden=${texto(s.orden)}" class="mt-3 inline-block text-sm text-granate-700 underline">Ver todas</a>` : ``}
      </div>
    `)}
  </div>

  <!-- ===== Tu actividad (sección inferior compacta) ===== -->
  <section class="pt-2">
    <h3 class="text-sm font-semibold text-slate-500 uppercase tracking-wide">Tu actividad</h3>
    <div class="mt-3 grid gap-4 sm:grid-cols-3">
      <!-- Resumen semanal -->
      <a href="${texto(url({...s}, "notificaciones:lista"))}" class="rounded-2xl border border-slate-200 bg-white p-4 hover:shadow-sm transition flex items-center gap-3">
        <span class="h-10 w-10 shrink-0 rounded-xl bg-granate-50 text-granate-700 grid place-items-center"><i data-lucide="calendar-days" class="w-5 h-5"></i></span>
        <span class="min-w-0">
          <span class="block text-sm font-semibold text-slate-800">Resumen semanal</span>
          <span class="block text-xs text-slate-500">${texto(s.resumen_n)} oportunidad${texto(pluralize(s.resumen_n, "es"))} esta semana</span>
        </span>
      </a>
      <!-- Credencial pública -->
      <a href="${texto(url({...s}, "usuarios:credencial_config"))}" class="rounded-2xl border border-slate-200 bg-white p-4 hover:shadow-sm transition flex items-center gap-3">
        <span class="h-10 w-10 shrink-0 rounded-xl bg-granate-50 text-granate-700 grid place-items-center"><i data-lucide="id-card" class="w-5 h-5"></i></span>
        <span class="min-w-0">
          <span class="block text-sm font-semibold text-slate-800">Credencial pública</span>
          <span class="block text-xs ${(truth(s.talento?.cred_activa)) ? `text-exito` : `text-slate-500`}">${(truth(s.talento?.cred_activa)) ? `Activa · compartible` : `Inactiva · actívala`}</span>
        </span>
      </a>
      <!-- Guardadas -->
      <a href="${texto(url({...s}, "usuarios:guardadas"))}" class="rounded-2xl border border-slate-200 bg-white p-4 hover:shadow-sm transition flex items-center gap-3">
        <span class="h-10 w-10 shrink-0 rounded-xl bg-granate-50 text-granate-700 grid place-items-center"><i data-lucide="heart" class="w-5 h-5"></i></span>
        <span class="min-w-0">
          <span class="block text-sm font-semibold text-slate-800">Guardadas</span>
          <span class="block text-xs text-slate-500">${texto(s.n_guardadas)} convocatoria${texto(pluralize(s.n_guardadas))} guardada${texto(pluralize(s.n_guardadas))}</span>
        </span>
      </a>
    </div>
  </section>
</div>`;
}

// usuarios/perfil.html · dashboard_content
export function v_usuarios_perfil_dashboard_content(s) {
  return `<div class="max-w-4xl space-y-6">

  <!-- 1) Identidad académica + completitud -->
  <div class="grid gap-6 lg:grid-cols-3">
    <div class="lg:col-span-2 rounded-xl border border-slate-200 bg-white p-5">
      <h2 class="font-semibold text-slate-800">Identidad académica</h2>
      <dl class="mt-3 grid grid-cols-2 gap-3 text-sm">
        <div><dt class="text-slate-400">Carrera</dt><dd class="font-medium text-slate-800">${texto(predeterminado(s.carrera?.nombre, "—"))}</dd></div>
        <div><dt class="text-slate-400">Estado</dt><dd class="font-medium text-slate-800">${texto(predeterminado(s.talento?.get_estado_academico_display, "—"))}</dd></div>
      </dl>
      <a href="${texto(url({...s}, "usuarios:credencial_config"))}" class="mt-4 inline-flex items-center gap-1.5 text-sm text-granate-700 font-medium hover:underline">
        <i data-lucide="id-card" class="w-4 h-4"></i> Configurar mi credencial pública
      </a>
    </div>

    <!-- Medidor de completitud -->
    <div class="rounded-xl border border-slate-200 bg-white p-5">
      <div class="flex items-center justify-between">
        <h2 class="font-semibold text-slate-800">Tu perfil</h2>
        <span class="text-sm font-bold text-granate-700">${texto(s.completitud?.pct)}%</span>
      </div>
      <div class="mt-2 h-2 rounded-full bg-slate-100 overflow-hidden">
        <div class="h-full rounded-full bg-granate-600" style="width: ${texto(s.completitud?.pct)}%"></div>
      </div>
      <p class="mt-2 text-xs text-slate-500">Un perfil más completo mejora tus recomendaciones.</p>
      <ul class="mt-3 space-y-1.5 text-sm">
        ${repetir(s.completitud?.items, (fila12, j12) => `
        <li class="flex items-center gap-2 ${(truth(fila12?.done)) ? `text-slate-500` : `text-slate-700`}">
          ${(truth(fila12?.done)) ? `<i data-lucide="check-circle-2" class="w-4 h-4 text-exito"></i>
          ` : `<i data-lucide="circle" class="w-4 h-4 text-slate-300"></i>`}
          ${texto(fila12?.label)}
        </li>
        `)}
      </ul>
    </div>
  </div>

  <!-- 2) Credenciales -->
  <div class="rounded-xl border border-slate-200 bg-white p-5">
    <h2 class="font-semibold text-slate-800">Mis credenciales</h2>
    <p class="text-xs text-slate-400 mt-0.5">🟢 verificadas por la UNSA (solo lectura) · ⚪ autodeclaradas (editables).</p>
    <ul class="mt-3 divide-y divide-slate-100 border border-slate-200 rounded-lg">
      ${repetir(s.credenciales, (fila30, j30) => `
      <li class="flex items-center justify-between gap-3 px-4 py-3 text-sm">
        <span class="min-w-0">
          <span class="font-medium text-slate-800">${texto(fila30?.get_tipo_display)}</span>
          <span class="text-slate-500">— ${texto(fila30?.detalle)}</span>
          ${(truth(fila30?.verificada)) ? `<span class="ml-1.5 inline-flex items-center gap-1 text-xs text-exito"><i data-lucide="badge-check" class="w-3.5 h-3.5"></i>verificada</span>
          ` : `<span class="ml-1.5 text-xs text-slate-400">⚪ autodeclarada</span>`}
        </span>
        ${(truth(fila30?.editable)) ? `
        <form method="post" data-accion="eliminar-credencial" data-id="${texto(fila30?.id)}">

          <button aria-label="Eliminar credencial: ${texto(fila30?.get_tipo_display)}" title="Eliminar"
                  class="inline-flex items-center gap-1 text-peligro hover:underline text-sm"><i data-lucide="trash-2" class="w-4 h-4"></i></button>
        </form>
        ` : `
        <span class="inline-flex items-center gap-1 text-xs text-slate-400"><i data-lucide="lock" class="w-3.5 h-3.5"></i>solo lectura</span>
        `}
      </li>
      `, `
      <li class="px-4 py-6 text-sm text-slate-400 text-center">Aún no agregas credenciales.</li>
      `)}
    </ul>

    <form data-accion="agregar-credencial" method="post" class="mt-4 flex flex-wrap items-end gap-3">

      <div class="campo">${marca(s.cred_form?.tipo?.label_tag)} ${marca(s.cred_form?.tipo)}</div>
      <div class="campo flex-1 min-w-[12rem]">${marca(s.cred_form?.detalle?.label_tag)} ${marca(s.cred_form?.detalle)}</div>
      <label class="text-sm flex items-center gap-2 pb-2">${marca(s.cred_form?.visible_para_empresas)} visible</label>
      <button name="agregar_credencial" value="1"
              class="inline-flex items-center gap-1.5 rounded-lg bg-granate-700 px-4 py-2 text-white text-sm hover:bg-granate-800">
        <i data-lucide="plus" class="w-4 h-4"></i> Agregar
      </button>
    </form>
  </div>

  <!-- 3) Preferencias -->
  <div class="rounded-xl border border-slate-200 bg-white p-5">
    <h2 class="font-semibold text-slate-800">Preferencias</h2>
    <form data-accion="preferencias" method="post" class="mt-4 space-y-5 text-sm">

      <div class="grid sm:grid-cols-2 gap-4">
        <div class="campo">${marca(s.pref_form?.carrera?.label_tag)} ${marca(s.pref_form?.carrera)}</div>
        <div class="campo">${marca(s.pref_form?.estado_academico?.label_tag)} ${marca(s.pref_form?.estado_academico)}</div>
      </div>
      <div>
        <p class="font-medium text-slate-700">Carreras afines de interés</p>
        <p class="text-xs text-slate-500 mt-0.5">Verás también convocatorias de estas carreras.</p>
        <div class="chips mt-2 flex flex-wrap gap-2 max-h-44 overflow-y-auto p-1 rounded-lg border border-slate-200">
          ${repetir(s.pref_form?.carreras_extra, (fila80, j80) => `
            <label>${marca(fila80?.control)} ${texto(fila80?.choice_label)}</label>
          `)}
        </div>
      </div>

      <!-- Matriz tri-estado de tipos -->
      <div>
        <p class="font-medium text-slate-700">Tipos de convocatoria</p>
        <p class="text-xs text-slate-500 mt-0.5">Marca cuáles prefieres ver primero o silenciar.</p>
        <div class="mt-3 overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="text-xs text-slate-500 text-center">
                <th class="text-left font-medium pb-2">Tipo</th>
                <th class="font-medium pb-2 px-2">Preferido</th>
                <th class="font-medium pb-2 px-2">Normal</th>
                <th class="font-medium pb-2 px-2">Silenciar</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-100">
              ${repetir(s.tipos_estado, (fila88, j88) => `
              <tr>
                <td class="py-2 text-slate-700">${texto(fila88?.label)}</td>
                <td class="py-2 px-2 text-center"><input type="radio" name="tipo_${texto(fila88?.value)}" value="preferido" ${(fila88?.estado === "preferido") ? `checked` : ``} style="accent-color:#2E7D5B" aria-label="${texto(fila88?.label)}: preferido"></td>
                <td class="py-2 px-2 text-center"><input type="radio" name="tipo_${texto(fila88?.value)}" value="normal" ${(fila88?.estado === "normal") ? `checked` : ``} aria-label="${texto(fila88?.label)}: normal"></td>
                <td class="py-2 px-2 text-center"><input type="radio" name="tipo_${texto(fila88?.value)}" value="silenciado" ${(fila88?.estado === "silenciado") ? `checked` : ``} style="accent-color:#C0392B" aria-label="${texto(fila88?.label)}: silenciar"></td>
              </tr>
              `)}
            </tbody>
          </table>
        </div>
      </div>

      <div class="campo max-w-xs">${marca(s.pref_form?.frecuencia?.label_tag)} ${marca(s.pref_form?.frecuencia)}</div>
      <button name="guardar_preferencias" value="1"
              class="inline-flex items-center gap-1.5 rounded-lg bg-granate-700 px-4 py-2 text-white hover:bg-granate-800">
        <i data-lucide="save" class="w-4 h-4"></i> Guardar preferencias
      </button>
    </form>
  </div>
</div>`;
}

// usuarios/guardadas.html · dashboard_content
export function v_usuarios_guardadas_dashboard_content(s) {
  return `<div class="max-w-screen-2xl">
  <div class="grid gap-5 lg:grid-cols-2 2xl:grid-cols-3">
    ${repetir(s.items, (fila2, j2) => `
      ${v_convocatorias_oportunidad({...s, item: fila2, item: fila2, guardadas_ids: s.guardadas_ids})}
    `, `
      <div class="lg:col-span-2 2xl:col-span-3 rounded-2xl border border-dashed border-slate-300 p-12 text-center">
        <div class="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-granate-50 text-granate-700">
          <i data-lucide="heart" class="w-6 h-6"></i>
        </div>
        <p class="mt-3 font-medium text-slate-700">Aún no guardas convocatorias</p>
        <p class="mt-1 text-sm text-slate-500">Guarda las que te interesen para revisarlas luego.</p>
        <a href="${texto(url({...s}, "usuarios:dashboard"))}" class="mt-3 inline-block text-sm text-granate-700 underline">Explorar convocatorias</a>
      </div>
    `)}
  </div>
</div>`;
}

// usuarios/historial.html · dashboard_content
export function v_usuarios_historial_dashboard_content(s) {
  return `<div class="max-w-screen-2xl">
  <div class="grid gap-5 lg:grid-cols-2 2xl:grid-cols-3">
    ${repetir(s.items, (fila2, j2) => `
      ${v_convocatorias_oportunidad({...s, item: fila2, item: fila2, guardadas_ids: s.guardadas_ids})}
    `, `
      <div class="lg:col-span-2 2xl:col-span-3 rounded-2xl border border-dashed border-slate-300 p-12 text-center">
        <div class="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-granate-50 text-granate-700">
          <i data-lucide="history" class="w-6 h-6"></i>
        </div>
        <p class="mt-3 font-medium text-slate-700">Todavía no ves convocatorias</p>
        <p class="mt-1 text-sm text-slate-500">Las que abras aparecerán aquí.</p>
        <a href="${texto(url({...s}, "usuarios:dashboard"))}" class="mt-3 inline-block text-sm text-granate-700 underline">Explorar convocatorias</a>
      </div>
    `)}
  </div>
</div>`;
}

// usuarios/credencial_config.html · dashboard_content
export function v_usuarios_credencial_config_dashboard_content(s) {
  return `<div class="max-w-2xl space-y-6">
  <a href="${texto(url({...s}, "usuarios:perfil"))}" class="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-granate-700">
    <i data-lucide="arrow-left" class="w-4 h-4"></i> Volver a mi perfil
  </a>

  <div class="rounded-xl border border-slate-200 bg-white p-6">
    <div class="flex items-start justify-between gap-4">
      <div>
        <h2 class="font-semibold text-slate-800">Carta de presentación verificada</h2>
        <p class="mt-1 text-sm text-slate-600 max-w-md">
          Opt-in y <strong>no es una red social</strong>: solo quien tenga el enlace puede verla,
          no es indexable por buscadores y puedes revocarla cuando quieras (Ley 29733).
        </p>
      </div>
      <span class="shrink-0 inline-flex items-center gap-1.5 text-xs font-medium rounded-full px-2.5 py-1
        ${(truth(s.talento?.cred_activa)) ? `bg-exito/10 text-exito` : `bg-slate-100 text-slate-500`}">
        <span class="h-2 w-2 rounded-full ${(truth(s.talento?.cred_activa)) ? `bg-exito` : `bg-slate-400`}"></span>
        ${(truth(s.talento?.cred_activa)) ? `Activa` : `Inactiva`}
      </span>
    </div>

    ${(truth(s.talento?.cred_activa)) ? `
    <div class="mt-5" x-data="{ copiado: false, url: window.location.href.split('#')[0] + '${texto(url({...s}, "usuarios:credencial_publica", s.talento?.cred_slug))}' }">
      <label for="credencial-enlace" class="text-xs text-slate-400">Tu enlace público</label>
      <div class="mt-1 flex items-center gap-2">
        <input id="credencial-enlace" type="text" readonly :value="url"
               class="flex-1 min-w-0 border border-slate-300 rounded-lg px-3 py-2 text-sm bg-slate-50 text-slate-600">
        <button type="button"
                @click="navigator.clipboard.writeText(url); copiado=true; setTimeout(()=>copiado=false,1500)"
                class="shrink-0 inline-flex items-center gap-1.5 rounded-lg bg-granate-700 px-3 py-2 text-sm font-medium text-white hover:bg-granate-800">
          <i data-lucide="copy" class="w-4 h-4"></i> <span x-text="copiado ? '¡Copiado!' : 'Copiar'"></span>
        </button>
      </div>
      <div class="mt-4 flex flex-wrap gap-3">
        <a href="${texto(url({...s}, "usuarios:credencial_publica", s.talento?.cred_slug))}" target="_blank"
           class="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50">
          <i data-lucide="external-link" class="w-4 h-4"></i> Ver cómo la ven
        </a>
        <form data-accion="revocar-credencial" method="post">

          <button name="accion" value="revocar"
                  class="inline-flex items-center gap-1.5 rounded-lg border border-peligro px-4 py-2 text-sm font-medium text-peligro hover:bg-peligro/5">
            <i data-lucide="link-2-off" class="w-4 h-4"></i> Revocar enlace
          </button>
        </form>
      </div>
    </div>
    ` : `
    <form data-accion="publicar-credencial" method="post" class="mt-5">

      <button name="accion" value="activar"
              class="inline-flex items-center gap-2 rounded-lg bg-granate-700 px-5 py-2.5 font-medium text-white hover:bg-granate-800">
        <i data-lucide="link" class="w-4 h-4"></i> Activar mi carta de presentación
      </button>
    </form>
    `}
  </div>

  <!-- Qué se mostrará -->
  <div class="rounded-xl border border-slate-200 bg-white p-6">
    <h3 class="font-semibold text-slate-800">Qué verán las empresas</h3>
    <p class="text-xs text-slate-400 mt-0.5">Solo las credenciales marcadas como «visibles» en tu perfil.</p>
    <ul class="mt-3 space-y-2 text-sm">
      ${repetir(s.visibles, (fila36, j36) => `
      <li class="flex items-center gap-2 text-slate-700">
        ${(truth(fila36?.verificada)) ? `<i data-lucide="badge-check" class="w-4 h-4 text-exito"></i>` : `<i data-lucide="circle-dot" class="w-4 h-4 text-slate-400"></i>`}
        <span class="font-medium">${texto(fila36?.get_tipo_display)}</span> — ${texto(fila36?.detalle)}
      </li>
      `, `
      <li class="text-slate-400">No has marcado ninguna credencial como visible todavía.</li>
      `)}
    </ul>
    ${(truth(s.ocultas)) ? `
    <p class="mt-3 text-xs text-slate-400">${texto(s.ocultas)} credencial${texto(pluralize(s.ocultas, "es"))} oculta${texto(pluralize(s.ocultas))} ·
      <a href="${texto(url({...s}, "usuarios:perfil"))}" class="text-granate-700 underline">gestionar visibilidad</a></p>
    ` : ``}
  </div>
</div>`;
}

// usuarios/credencial_publica.html · content
export function v_usuarios_credencial_publica_content(s) {
  return `<main class="max-w-[1200px] mx-auto px-4 sm:px-6 py-8 lg:py-10">
  <!-- Membrete (solo impresión / PDF) -->
  <div class="print-only" style="text-align:center; margin-bottom:10mm;">
    <p style="font-size:11pt; font-weight:700; color:#0F172A;">Constancia de credenciales</p>
    <p style="font-size:9pt; color:#475569;">CONECTA UNSA · Universidad Nacional de San Agustín de Arequipa</p>
  </div>

  <div class="grid gap-6 lg:grid-cols-3 items-start">

    <!-- ===== Columna izquierda (perfil + credenciales) ===== -->
    <section class="lg:col-span-2 space-y-6">
      <!-- Perfil -->
      <div class="rounded-2xl border border-slate-200 bg-white p-6 sm:p-8 shadow-sm">
        <div class="flex flex-col sm:flex-row sm:items-center gap-5">

          <span class="h-24 w-24 shrink-0 mx-auto sm:mx-0 rounded-full bg-granate-100 text-granate-700 grid place-items-center text-4xl font-bold ring-4 ring-granate-50">
            ${texto(upper(first(predeterminado(s.talento?.usuario?.get_full_name, s.talento?.usuario?.username))))}
          </span>
          <div class="text-center sm:text-left min-w-0">
            <h1 class="text-2xl sm:text-3xl font-bold text-[#0F172A]">
              ${texto(predeterminado(s.talento?.usuario?.get_full_name, s.talento?.usuario?.username))}
            </h1>
            <p class="mt-1 text-lg text-granate-700 font-medium">${texto(predeterminado(s.carrera?.nombre, "—"))}</p>
            <p class="text-slate-500">${texto(predeterminado(s.talento?.get_estado_academico_display, ""))}</p>
            <span class="mt-3 inline-flex items-center gap-1.5 rounded-full bg-exito/10 text-exito text-xs font-semibold px-2.5 py-1">
              <i data-lucide="${s.talento?.identidad_verificada ? "shield-check" : "shield"}" class="w-3.5 h-3.5"></i> ${s.talento?.identidad_verificada ? "Identidad verificada por la UNSA" : "Perfil autodeclarado"}
            </span>
          </div>
        </div>
      </div>

      <!-- Credenciales -->
      <div class="rounded-2xl border border-slate-200 bg-white p-6 sm:p-8 shadow-sm">
        <h2 class="text-lg font-bold text-[#0F172A]">Credenciales y logros</h2>
        <div class="mt-4 grid gap-4 sm:grid-cols-2">
          ${repetir(s.credenciales, (fila12, j12) => `
          <div class="group flex items-start gap-3 rounded-xl border border-slate-200 p-4 transition hover:shadow-md hover:border-granate-200 hover:-translate-y-0.5">
            <span class="h-10 w-10 shrink-0 rounded-xl bg-granate-50 text-granate-700 grid place-items-center">
              <i data-lucide="${texto(fila12?.icono)}" class="w-5 h-5"></i>
            </span>
            <div class="min-w-0">
              <p class="font-semibold text-slate-800 leading-snug">${texto(fila12?.obj?.get_tipo_display)}</p>
              <p class="text-sm text-slate-500">${texto(fila12?.obj?.detalle)}</p>
              <span class="mt-1.5 inline-flex items-center gap-1 text-xs ${(truth(fila12?.obj?.verificada)) ? `text-exito` : `text-slate-400`}">
                ${(truth(fila12?.obj?.verificada)) ? `<i data-lucide="badge-check" class="w-3.5 h-3.5"></i> Verificada` : `Autodeclarada`}
                · ${texto(fila12?.obj?.anio)}
              </span>
            </div>
          </div>
          `, `
          <p class="text-sm text-slate-400 sm:col-span-2">Sin credenciales públicas.</p>
          `)}
        </div>
      </div>
    </section>

    <!-- ===== Columna derecha (académico + verificación + acciones) ===== -->
    <aside class="space-y-6">
      <!-- Información académica -->
      <div class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 class="text-sm font-bold text-[#0F172A] uppercase tracking-wide">Información académica</h2>
        <dl class="mt-4 space-y-3 text-sm">
          <div class="flex items-center gap-3"><i data-lucide="graduation-cap" class="w-4 h-4 text-granate-700"></i><span class="text-slate-500 w-24">Carrera</span><span class="font-medium text-slate-800">${texto(predeterminado(s.carrera?.nombre, "—"))}</span></div>
          <div class="flex items-center gap-3"><i data-lucide="user-round" class="w-4 h-4 text-granate-700"></i><span class="text-slate-500 w-24">Estado</span><span class="font-medium text-slate-800">${texto(predeterminado(s.talento?.get_estado_academico_display, "—"))}</span></div>
          <div class="flex items-center gap-3"><i data-lucide="landmark" class="w-4 h-4 text-granate-700"></i><span class="text-slate-500 w-24">Universidad</span><span class="font-medium text-slate-800">UNSA</span></div>
          <div class="flex items-center gap-3"><i data-lucide="map-pin" class="w-4 h-4 text-granate-700"></i><span class="text-slate-500 w-24">Sede</span><span class="font-medium text-slate-800">Arequipa, Perú</span></div>
        </dl>
      </div>

      <!-- Verificación -->
      <div class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm text-center">
        <div data-qr class="mx-auto h-40 w-40 rounded-xl border border-slate-200 p-2.5">${marca(s.qr_svg)}</div>
        <p class="mt-4 text-xs text-slate-400 uppercase tracking-wide">Código de verificación</p>
        <p class="font-mono text-sm font-semibold text-[#0F172A] tracking-wider break-all">${texto(s.codigo)}</p>
        <p class="mt-4 inline-flex items-start gap-2 text-xs text-slate-600 leading-relaxed text-left">
          <i data-lucide="shield-check" class="w-4 h-4 text-exito shrink-0 mt-0.5"></i>
          ${s.talento?.identidad_verificada
            ? `<span>Identidad validada por la <strong>Universidad Nacional de San Agustín de Arequipa</strong>.</span>`
            : `<span>Consulta la credencial en <strong>CONECTA UNSA</strong>.</span>`}
        </p>
      </div>

      <!-- Fechas -->
      <div class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <ul class="space-y-3 text-sm">
          <li class="flex items-center gap-3"><i data-lucide="calendar-plus" class="w-4 h-4 text-slate-400"></i><span class="text-slate-500 flex-1">Emitida</span><span class="font-medium text-slate-800">${texto(date(s.talento?.usuario?.date_joined, "d/m/Y"))}</span></li>
          ${s.verificada_en ? `<li class="flex items-center gap-3"><i data-lucide="badge-check" class="w-4 h-4 text-exito"></i><span class="text-slate-500 flex-1">Validada</span><span class="font-medium text-slate-800">${texto(date(s.verificada_en, "d/m/Y"))}</span></li>` : ""}
          <li class="flex items-center gap-3"><i data-lucide="infinity" class="w-4 h-4 text-slate-400"></i><span class="text-slate-500 flex-1">Vigencia</span><span class="font-medium text-slate-800">Permanente</span></li>
        </ul>
      </div>

      <!-- Acciones -->
      <div class="space-y-2 no-print" x-data="{ copiado: false }">
        <a href="https://www.linkedin.com/sharing/share-offsite/?url=${texto(urlencode(s.url_publica))}" target="_blank" rel="noopener"
           class="flex items-center justify-center gap-2 w-full rounded-xl bg-[#0A66C2] px-4 py-2.5 text-sm font-semibold text-white hover:opacity-90">
          <i data-lucide="linkedin" class="w-4 h-4"></i> Compartir en LinkedIn
        </a>
        <button type="button"
                @click="navigator.clipboard.writeText('${texto(s.url_publica)}'); copiado=true; setTimeout(()=>copiado=false,1500)"
                class="flex items-center justify-center gap-2 w-full rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50">
          <i data-lucide="link" class="w-4 h-4"></i> <span x-text="copiado ? '¡Enlace copiado!' : 'Compartir credencial'"></span>
        </button>
        <button type="button" onclick="window.print()"
                class="flex items-center justify-center gap-2 w-full rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50">
          <i data-lucide="download" class="w-4 h-4"></i> Descargar PDF
        </button>
      </div>
    </aside>
  </div>

  <!-- Pie de constancia (solo impresión / PDF) -->
  <div class="print-only" style="margin-top:10mm; padding-top:4mm; border-top:1px solid #e2e8f0; text-align:center; font-size:8pt; color:#64748b;">
    <p>Verifica la autenticidad de esta credencial escaneando el código QR o ingresando a:</p>
    <p style="color:#0F172A; word-break:break-all;">${texto(s.url_publica)}</p>
    <p>Código de verificación: <strong>${texto(s.codigo)}</strong> · Documento generado por CONECTA UNSA.</p>
  </div>
</main>`;
}

// convocatorias/detalle.html · dashboard_content
export function v_convocatorias_detalle_dashboard_content(s) {
  return `<div class="max-w-6xl">
  <a href="${texto(url({...s}, "usuarios:dashboard"))}" class="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-granate-700">
    <i data-lucide="arrow-left" class="w-4 h-4"></i> Volver al panel
  </a>

  <!-- ===== Encabezado del puesto ===== -->
  <div class="mt-4 rounded-2xl border border-slate-200 bg-white overflow-hidden shadow-sm">
    ${(truth(s.conv?.empresa?.banner_src)) ? `
    <div class="h-28 sm:h-36 bg-gradient-to-r from-granate-800 to-granate-700">
      <img src="${texto(imagen(s.conv?.empresa?.banner_src))}" alt="" class="h-full w-full object-cover opacity-90">
    </div>
    ` : `
    <div class="h-3 bg-gradient-to-r from-granate-800 to-granate-600"></div>
    `}
    <div class="p-5 sm:p-7">
      <div class="flex flex-col sm:flex-row sm:items-start gap-4">
        ${(truth(s.conv?.empresa?.logo_src)) ? `
        <img src="${texto(imagen(s.conv?.empresa?.logo_src))}" alt="" class="h-16 w-16 sm:h-20 sm:w-20 shrink-0 rounded-2xl object-cover border border-slate-200 bg-white ${(truth(s.conv?.empresa?.banner_src)) ? `-mt-14 sm:-mt-16 ring-4 ring-white` : ``}">
        ` : `
        <span class="h-16 w-16 shrink-0 rounded-2xl bg-granate-100 text-granate-700 grid place-items-center text-2xl font-bold">${texto(upper(slice(predeterminado(s.conv?.empresa?.nombre_comercial, s.conv?.empresa?.razon_social), ":1")))}</span>
        `}
        <div class="min-w-0 flex-1">
          <h1 class="text-2xl sm:text-3xl font-bold text-slate-900 leading-tight">${texto(s.conv?.titulo)}</h1>
          <p class="mt-1 flex flex-wrap items-center gap-x-2 gap-y-1 text-slate-600">
            <span class="font-medium text-slate-700">${texto(s.conv?.empresa)}</span>
            ${(truth(s.conv?.empresa?.verificada)) ? `<span class="inline-flex items-center gap-1 text-exito text-sm"><i data-lucide="badge-check" class="w-4 h-4"></i> Verificada</span>` : ``}
          </p>
          <!-- Meta chips -->
          <div class="mt-3 flex flex-wrap items-center gap-2 text-xs">
            <span class="inline-flex items-center gap-1 rounded-full bg-granate-50 text-granate-700 font-medium px-2.5 py-1">${texto(s.conv?.get_tipo_display)}</span>
            ${(truth(s.conv?.modalidad)) ? `<span class="inline-flex items-center gap-1 rounded-full bg-slate-100 text-slate-600 px-2.5 py-1"><i data-lucide="monitor" class="w-3.5 h-3.5"></i>${texto(s.conv?.get_modalidad_display)}</span>` : ``}
            ${(truth(s.conv?.ubicacion)) ? `<span class="inline-flex items-center gap-1 rounded-full bg-slate-100 text-slate-600 px-2.5 py-1"><i data-lucide="map-pin" class="w-3.5 h-3.5"></i>${texto(s.conv?.ubicacion)}</span>` : ``}
            ${(truth(s.conv?.discapacidad)) ? `<span class="inline-flex items-center gap-1 rounded-full bg-exito/10 text-exito px-2.5 py-1"><i data-lucide="accessibility" class="w-3.5 h-3.5"></i>Inclusiva</span>` : ``}
          </div>
        </div>
        <div class="shrink-0">
          ${v_convocatorias_transparencia({...s, et: s.conv?.etiqueta_transparencia, pct: s.conv?.transparencia_pct, variant: "pill"})}
        </div>
      </div>
    </div>
  </div>

  <!-- ===== Dos columnas: contenido + panel de postulación ===== -->
  <div class="mt-6 grid gap-6 lg:grid-cols-3 items-start">

    <!-- Columna principal -->
    <div class="lg:col-span-2 space-y-6">
      ${(truth(s.chips)) ? `
      <div class="rounded-2xl border border-granate-100 bg-granate-50/50 p-5">
        <div class="flex items-center justify-between gap-3">
          <p class="text-sm font-semibold text-granate-700 flex items-center gap-1.5"><i data-lucide="sparkles" class="w-4 h-4"></i> Compatible con tu perfil</p>
          <span class="text-sm font-bold ${(s.match >= 80) ? `text-exito` : (s.match >= 60) ? `text-granate-700` : `text-slate-500`}">${texto(s.match)}%</span>
        </div>
        <div class="mt-2 h-2 rounded-full bg-white overflow-hidden" role="img" aria-label="Compatibilidad ${texto(s.match)} por ciento">
          <div class="h-full rounded-full ${(s.match >= 80) ? `bg-exito` : (s.match >= 60) ? `bg-granate-600` : `bg-slate-400`}" style="width: ${texto(s.match)}%"></div>
        </div>
        <div class="mt-3 flex flex-wrap gap-1.5">
          ${repetir(s.chips, (fila78, j78) => `<span class="rounded-full bg-white border border-granate-100 text-granate-700 text-xs px-2.5 py-1">${texto(fila78)}</span>`)}
        </div>
      </div>
      ` : ``}

      ${(truth(s.conv?.descripcion)) ? `
      <div class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 class="text-base font-bold text-slate-900 flex items-center gap-2"><i data-lucide="file-text" class="w-4 h-4 text-granate-700"></i> Descripción y requisitos</h2>
        <p class="mt-3 text-sm text-slate-700 leading-relaxed whitespace-pre-line">${texto(s.conv?.descripcion)}</p>
      </div>
      ` : ``}

      ${(truth(s.conv?.beneficios)) ? `
      <div class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 class="text-base font-bold text-slate-900 flex items-center gap-2"><i data-lucide="gift" class="w-4 h-4 text-granate-700"></i> Beneficios</h2>
        <p class="mt-3 text-sm text-slate-700 leading-relaxed whitespace-pre-line">${texto(s.conv?.beneficios)}</p>
      </div>
      ` : ``}

      ${(truth(s.carreras_objetivo)) ? `
      <div class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 class="text-base font-bold text-slate-900 flex items-center gap-2"><i data-lucide="graduation-cap" class="w-4 h-4 text-granate-700"></i> Dirigida a</h2>
        <div class="mt-3 flex flex-wrap gap-1.5">
          ${repetir(s.carreras_objetivo, (fila100, j100) => `<span class="rounded-full bg-slate-100 text-slate-600 text-xs px-2.5 py-1">${texto(fila100)}</span>`)}
        </div>
      </div>
      ` : ``}
    </div>

    <!-- Panel lateral de postulación (pegajoso) -->
    <aside class="lg:sticky lg:top-20 space-y-4">
      <div class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 class="text-sm font-bold text-slate-900 uppercase tracking-wide">Resumen</h2>
        <dl class="mt-4 space-y-3 text-sm">
          <div class="flex items-center gap-3">
            <span class="h-8 w-8 shrink-0 rounded-lg bg-granate-50 text-granate-700 grid place-items-center"><i data-lucide="wallet" class="w-4 h-4"></i></span>
            <div><dt class="text-xs text-slate-400">Sueldo</dt>
              <dd class="font-semibold text-slate-800">${((truth(s.conv?.banda_salarial_min)) && (truth(s.conv?.banda_salarial_max)) && (!truth(s.conv?.salario_confidencial))) ? `S/ ${texto(decimalLocal(s.conv?.banda_salarial_min))}–${texto(decimalLocal(s.conv?.banda_salarial_max))}` : (truth(s.conv?.salario_confidencial)) ? `Confidencial` : `No indicado`}</dd></div>
          </div>
          <div class="flex items-center gap-3">
            <span class="h-8 w-8 shrink-0 rounded-lg bg-granate-50 text-granate-700 grid place-items-center"><i data-lucide="clock" class="w-4 h-4"></i></span>
            <div><dt class="text-xs text-slate-400">Duración</dt><dd class="font-semibold text-slate-800">${texto(predeterminado(s.conv?.duracion_estimada, "—"))}</dd></div>
          </div>
          ${(truth(s.conv?.vacantes)) ? `
          <div class="flex items-center gap-3">
            <span class="h-8 w-8 shrink-0 rounded-lg bg-granate-50 text-granate-700 grid place-items-center"><i data-lucide="users" class="w-4 h-4"></i></span>
            <div><dt class="text-xs text-slate-400">Vacantes</dt><dd class="font-semibold text-slate-800">${texto(s.conv?.vacantes)}</dd></div>
          </div>
          ` : ``}
          <div class="flex items-center gap-3">
            <span class="h-8 w-8 shrink-0 rounded-lg ${(truth(s.conv?.cierra_pronto)) ? `bg-peligro/10 text-peligro` : `bg-granate-50 text-granate-700`} grid place-items-center"><i data-lucide="calendar-clock" class="w-4 h-4"></i></span>
            <div><dt class="text-xs text-slate-400">Fecha límite</dt>
              <dd class="font-semibold ${(truth(s.conv?.cierra_pronto)) ? `text-peligro` : `text-slate-800`}">
                ${texto(predeterminado(date(s.conv?.fecha_limite, "j M Y"), "—"))}
                ${((local141_d) => `${(local141_d === 0) ? `· hoy` : (local141_d === 1) ? `· mañana` : (local141_d > 1) ? `· faltan ${texto(local141_d)} días` : ``}`)(s.conv?.dias_para_cierre)}
              </dd></div>
          </div>
        </dl>

        <div class="mt-5 space-y-2">
          ${s.puede_postular ? `<a href="#" data-accion="postular" data-id="${texto(s.conv?.id)}"
             class="flex items-center justify-center gap-2 w-full rounded-xl bg-granate-700 px-5 py-3 font-semibold text-white hover:bg-granate-800">
            ${(truth(s.conv?.medio_es_correo)) ? `Postular por correo <i data-lucide="mail" class="w-4 h-4"></i>
            ` : `Postular ahora <i data-lucide="external-link" class="w-4 h-4"></i>`}
          </a>` : ``}
          ${s.puede_guardar ? `<form method="post" data-accion="guardar-convocatoria-usuario" data-id="${texto(s.conv?.id)}">

            <input type="hidden" name="next" value="${texto(s.request?.path)}">
            <button class="flex items-center justify-center gap-2 w-full rounded-xl border px-5 py-3 font-semibold
              ${(truth(s.guardada)) ? `border-granate-700 text-granate-700 hover:bg-granate-50` : `border-slate-300 text-slate-700 hover:bg-slate-50`}">
              ${(truth(s.guardada)) ? `<i data-lucide="bookmark-check" class="w-4 h-4"></i> Guardada` : `<i data-lucide="bookmark" class="w-4 h-4"></i> Guardar`}
            </button>
          </form>` : ``}
        </div>
        ${s.puede_postular ? `
        <p class="mt-3 inline-flex items-start gap-1.5 text-xs text-slate-500 leading-relaxed">
          ${(truth(s.conv?.medio_es_correo)) ? `<i data-lucide="mail" class="w-3.5 h-3.5 mt-0.5 shrink-0"></i><span>Envía tu CV por correo a la empresa.</span>
          ` : `<i data-lucide="external-link" class="w-3.5 h-3.5 mt-0.5 shrink-0"></i><span>Postulas en el sitio web de la empresa.</span>`}
        </p>
        ` : ``}
        <p class="mt-2 text-xs text-slate-400 leading-relaxed">
          CONECTA UNSA no gestiona la selección; la postulación es directa con la empresa.
        </p>
      </div>
    </aside>
  </div>
</div>`;
}
