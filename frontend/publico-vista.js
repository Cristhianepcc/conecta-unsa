import { decimalLocal, texto, marca, truth, url, estatico, imagen, repetir, predeterminado, pluralize, date, slice, timesince } from "./marcado.js";
import { v_usuarios_valor_login, v_core_valor_granate, v_core_beneficio } from "./componentes-vista.js";

// usuarios/login.html · content
export function v_usuarios_login_content(s) {
  return `<div class="grid lg:grid-cols-[5fr_7fr] min-h-screen">

  <!-- ===== Panel de marca (foto del campus + velo granate) ===== -->
  <aside class="hidden lg:flex flex-col justify-between text-white p-10 relative overflow-hidden bg-granate-800">
    <!-- Fondo: foto aérea del campus UNSA -->
    <img src="${texto(estatico("img/landing-pabello.jpg"))}" alt=""
         class="absolute inset-0 h-full w-full object-cover">
    <!-- Velo granate para legibilidad del texto -->
    <div class="absolute inset-0 bg-gradient-to-br from-granate-900/95 via-granate-800/90 to-granate-700/80"></div>

    <div class="relative">
      <div class="flex items-center gap-3">
        <span class="inline-flex items-center bg-white rounded-md px-2 py-1">
          <img src="${texto(estatico("img/LOGO_UNSA.png"))}" alt="UNSA" class="h-8 w-auto">
        </span>
      </div>
      <p class="mt-6 text-xl font-bold">CONECTA <span class="text-white">UNSA</span></p>
      <p class="text-sm text-white/70">Comunicamos oportunidades, conectamos futuro.</p>
    </div>

    <div class="relative mt-10">
      <h2 class="text-3xl font-bold leading-tight">
        Oportunidades laborales relevantes para <span class="text-white underline decoration-white/40">egresados UNSA</span>
      </h2>
      <ul class="mt-8 space-y-5">
        ${v_usuarios_valor_login({...s, icono: "shield-check", titulo: "Información verificada", texto: "Convocatorias revisadas y validadas."})}
        ${v_usuarios_valor_login({...s, icono: "target", titulo: "Comunicación pertinente", texto: "Recibe solo oportunidades relacionadas a tu perfil."})}
        ${v_usuarios_valor_login({...s, icono: "bell-minus", titulo: "Menos saturación", texto: "Resúmenes semanales y preferencias configurables."})}
        ${v_usuarios_valor_login({...s, icono: "badge-check", titulo: "Transparencia institucional", texto: "Información clara, completa y confiable."})}
      </ul>
    </div>

    <p class="relative text-xs text-white/50">
      © 2026 Universidad Nacional de San Agustín de Arequipa.
    </p>
  </aside>

  <!-- ===== Panel de formulario ===== -->
  <main class="flex items-center justify-center p-6 sm:p-10 bg-white">
    <div class="w-full max-w-md" x-data="{ puerta: 'unsa' }">
      <div class="flex justify-end">
        <a href="${texto(url({...s}, "core:como_funciona"))}" class="text-sm text-slate-400 hover:text-granate-700">¿Necesitas ayuda?</a>
      </div>

      <!-- Logo en móvil (donde el panel granate no se ve) -->
      <a href="${texto(url({...s}, "core:home"))}" class="lg:hidden flex items-center gap-2 mb-6">
        <img src="${texto(estatico("img/LOGO_UNSA.png"))}" alt="UNSA" class="h-9 w-auto">
        <span class="font-bold text-slate-800">CONECTA <span class="text-granate-700">UNSA</span></span>
      </a>

      ${marca(s.html_mensaje)}
      <h1 class="text-2xl font-bold text-slate-800">
        Iniciar sesión en <span class="text-granate-700">CONECTA UNSA</span>
      </h1>
      <p class="mt-1 text-sm text-slate-500">Accede a oportunidades laborales relevantes y confiables.</p>

      <!-- Pestañas (las 2 puertas; la pestaña NO otorga el rol) -->
      <div class="mt-7 flex border-b border-slate-200" role="tablist">
        <button type="button" role="tab" @click="puerta='unsa'" :aria-selected="puerta==='unsa'"
                :class="puerta==='unsa' ? 'text-granate-700 border-granate-700' : 'text-slate-500 border-transparent'"
                class="flex items-center gap-2 px-4 py-2.5 -mb-px border-b-2 font-medium text-sm">
          <i data-lucide="graduation-cap" class="w-4 h-4"></i> Soy de la UNSA
        </button>
        <button type="button" role="tab" data-puerta="empresa" @click="puerta='empresa'" :aria-selected="puerta==='empresa'"
                :class="puerta==='empresa' ? 'text-granate-700 border-granate-700' : 'text-slate-500 border-transparent'"
                class="flex items-center gap-2 px-4 py-2.5 -mb-px border-b-2 font-medium text-sm">
          <i data-lucide="building-2" class="w-4 h-4"></i> Soy empresa
        </button>
      </div>

      <!-- Puerta UNSA: Google -->
      <div x-show="puerta==='unsa'" class="mt-7">
        <p class="text-sm text-slate-600">
          Usa tu correo institucional <strong>@unsa.edu.pe</strong>

        </p>
        <a href="${texto(url({...s}, "google_login"))}"
           class="mt-4 flex items-center justify-center gap-3 w-full rounded-lg border border-slate-300 bg-white py-3 font-medium text-slate-700 hover:bg-slate-50">
          <span class="font-bold text-granate-700">G</span> Continuar con Google
        </a>
        <p class="mt-3 text-xs text-slate-400">El personal administrativo también ingresa con Google;
          el sistema lo reconoce automáticamente.</p>
        <a class="mt-3 inline-block text-xs text-granate-700 hover:underline" href="#/google">Tengo una sesión institucional iniciada</a>
        ${s.demo ? `
        <details class="mt-4 rounded-lg border border-slate-200 p-3 text-sm">
          <summary class="cursor-pointer font-medium text-slate-700">Acceso de demostración</summary>
          <form method="post" data-accion="login-demo" class="mt-3 space-y-3">
            <div class="campo">
              <label for="demo-rol">Cuenta de demostración</label>
              <select id="demo-rol" name="rol">
                <option value="egresado">Egresado</option>
                <option value="admin">Moderación</option>
              </select>
            </div>
            <div class="campo">
              <label for="demo-clave">Contraseña de demostración</label>
              <input id="demo-clave" name="password" type="password" autocomplete="current-password" required>
            </div>
            <button type="submit" class="rounded-lg bg-granate-700 px-4 py-2 font-medium text-white">Entrar a la demostración</button>
          </form>
        </details>
        ` : ""}
      </div>

      <!-- Puerta Empresa: usuario / contraseña -->
      <div x-show="puerta==='empresa'" x-cloak class="mt-7">

        <form method="post" data-accion="login-empresa" class="space-y-4">

          ${repetir(s.form_empresa, (fila30, j30) => `
          <div class="campo">
            <label for="${texto(fila30?.id_for_label)}">${texto(fila30?.label)}</label>
            ${marca(fila30)}
            ${repetir(fila30?.errors, (fila38, j38) => `<p class="mt-1 text-xs text-peligro">${texto(fila38)}</p>`)}
          </div>
          `)}
          <div class="text-right">
            <a href="${texto(url({...s}, "account_reset_password"))}" class="text-xs text-granate-700 hover:underline">¿Olvidaste tu contraseña?</a>
          </div>
          <button type="submit"
                  class="w-full rounded-lg bg-granate-700 py-3 font-medium text-white hover:bg-granate-800">
            Iniciar sesión
          </button>
        </form>
        <p class="mt-4 text-sm text-slate-500">¿Tu empresa aún no tiene cuenta?
          <a href="${texto(url({...s}, "empresas:registro"))}" class="text-granate-700 font-medium hover:underline">Regístrala aquí</a>.</p>
      </div>

      <p class="mt-10 text-center text-xs text-slate-400">
        Plataforma institucional de la UNSA · Tus datos están protegidos.
        <a href="${texto(url({...s}, "core:privacidad"))}" class="text-granate-700 hover:underline">Política de Privacidad</a> (Ley 29733).
      </p>
    </div>
  </main>
</div>`;
}

// core/home.html · content
export function v_core_home_content(s) {
  return `<!-- ===================================================================== -->
<!-- HERO — foto institucional a sangre + dos puertas de acceso             -->
<!-- ===================================================================== -->
<section class="relative isolate bg-granate-800">
  <!-- Foto de fondo: granate sólido a la izquierda que revela la foto hacia la derecha -->
  <img src="${texto(estatico("img/landing-pabello.jpg"))}" alt=""
       class="absolute inset-0 -z-10 h-full w-full object-cover">
  <!-- Overlay: opaco a la izquierda (legibilidad), transparente a la derecha (revela imagen) -->
  <div class="absolute inset-0 -z-10 bg-gradient-to-r from-granate-800 from-5% via-granate-800/70 via-45% to-transparent"></div>

  <div class="shell pt-16 pb-32 sm:pt-24 sm:pb-36 lg:pt-28 lg:pb-44">
    <div class="max-w-3xl">
      <span class="inline-flex items-center gap-2 rounded-full bg-white/10 px-3.5 py-1.5 text-sm font-medium text-white ring-1 ring-white/20 backdrop-blur">
        <i data-lucide="shield-check" class="w-4 h-4"></i>
        Servicio oficial de la Universidad Nacional de San Agustín
      </span>

      <h1 class="mt-6 text-5xl font-bold leading-[1.04] tracking-tight text-white sm:text-6xl lg:text-7xl">
        Encuentra tu <span class="text-dorado">oportunidad ideal</span>
      </h1>
      <p class="mt-6 max-w-2xl text-lg text-white/85 sm:text-xl">
        Convocatorias <strong class="font-semibold text-white">verificadas por la UNSA</strong> y
        filtradas según tu carrera. Menos ruido, más oportunidades reales.
      </p>

      <!-- CTA primario + secundario -->
      <div class="mt-8 flex flex-col gap-3 sm:flex-row sm:items-center">
        <a href="${texto(url({...s}, "usuarios:login"))}"
           class="inline-flex items-center justify-center gap-2 rounded-lg bg-white px-7 py-3.5 text-base font-semibold text-granate-800 shadow-lg hover:bg-white/90">
          Ver convocatorias <i data-lucide="arrow-right" class="w-5 h-5"></i>
        </a>
        <a href="${texto(url({...s}, "core:como_funciona"))}"
           class="inline-flex items-center justify-center gap-2 rounded-lg border border-white/40 px-7 py-3.5 text-base font-medium text-white hover:bg-white/10">
          <i data-lucide="play-circle" class="w-5 h-5"></i> ¿Cómo funciona?
        </a>
      </div>

      <!-- Prueba social con métricas reales -->
      <div class="mt-7 flex flex-wrap items-center gap-x-5 gap-y-2 text-base text-white/80">
        <span class="inline-flex items-center gap-1.5"><i data-lucide="check-circle-2" class="w-4 h-4 text-dorado"></i><strong class="font-semibold text-white">${texto(s.metricas?.convocatorias_activas)}</strong> convocatorias activas</span>
        <span class="hidden sm:inline text-white/30">·</span>
        <span class="inline-flex items-center gap-1.5"><strong class="font-semibold text-white">${texto(s.metricas?.empresas_participantes)}</strong> empresas participantes</span>
        <span class="hidden sm:inline text-white/30">·</span>
        <span class="inline-flex items-center gap-1.5"><strong class="font-semibold text-white">${texto(s.metricas?.indice_transparencia)}%</strong> con información transparente</span>
      </div>
    </div>
  </div>

  <!-- Dos puertas de acceso, flotando sobre el borde inferior del hero -->
  <div class="shell relative -mb-16 translate-y-16">
    <div class="grid gap-5 sm:grid-cols-2">
      <!-- Egresado -->
      <a href="${texto(url({...s}, "usuarios:login"))}"
         class="group relative overflow-hidden rounded-2xl bg-white p-6 shadow-xl ring-1 ring-slate-100 transition hover:-translate-y-1 hover:shadow-2xl">
        <span class="absolute inset-y-0 left-0 w-1.5 bg-granate-700" aria-hidden="true"></span>
        <div class="flex items-start gap-4">
          <span class="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-granate-700 text-white shadow-sm">
            <i data-lucide="graduation-cap" class="w-7 h-7"></i>
          </span>
          <div class="min-w-0">
            <span class="text-xs font-semibold uppercase tracking-wide text-granate-700">Egresado / Estudiante</span>
            <h3 class="text-lg font-bold leading-tight text-slate-800">Busca tu oportunidad</h3>
            <p class="mt-1 text-sm text-slate-500">Convocatorias verificadas y alineadas con tu carrera.</p>
          </div>
        </div>
        <span class="mt-4 inline-flex items-center gap-1.5 text-sm font-semibold text-granate-700">
          Ver convocatorias <i data-lucide="arrow-right" class="w-4 h-4 transition group-hover:translate-x-1"></i>
        </span>
      </a>

      <!-- Empresa -->
      <a href="${texto(url({...s}, "empresas:registro"))}"
         class="group relative overflow-hidden rounded-2xl bg-white p-6 shadow-xl ring-1 ring-slate-100 transition hover:-translate-y-1 hover:shadow-2xl">
        <span class="absolute inset-y-0 left-0 w-1.5 bg-slate-800" aria-hidden="true"></span>
        <div class="flex items-start gap-4">
          <span class="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-slate-800 text-white shadow-sm">
            <i data-lucide="building-2" class="w-7 h-7"></i>
          </span>
          <div class="min-w-0">
            <span class="text-xs font-semibold uppercase tracking-wide text-slate-500">Empresa / Reclutador</span>
            <h3 class="text-lg font-bold leading-tight text-slate-800">Encuentra talento UNSA</h3>
            <p class="mt-1 text-sm text-slate-500">Publica tu convocatoria y llega a egresados calificados.</p>
          </div>
        </div>
        <span class="mt-4 inline-flex items-center gap-1.5 text-sm font-semibold text-slate-800">
          Publicar convocatoria <i data-lucide="arrow-right" class="w-4 h-4 transition group-hover:translate-x-1"></i>
        </span>
      </a>
    </div>
  </div>
</section>

<!-- ===================================================================== -->
<!-- BANDA DE MÉTRICAS — granate sólido, cifras grandes (estilo Bolsa UNI)   -->
<!-- ===================================================================== -->
<section class="bg-granate-700 pt-36 text-white">
  <div class="shell pb-12">
    <dl class="grid grid-cols-2 gap-x-6 gap-y-8 text-center sm:grid-cols-3 lg:grid-cols-5">
      <div>
        <i data-lucide="briefcase" class="mx-auto h-7 w-7 text-white/70"></i>
        <dd class="mt-2 text-3xl font-bold sm:text-4xl">${texto(s.metricas?.convocatorias_activas)}</dd>
        <dt class="text-xs text-white/70">convocatorias activas</dt>
      </div>
      <div>
        <i data-lucide="building-2" class="mx-auto h-7 w-7 text-white/70"></i>
        <dd class="mt-2 text-3xl font-bold sm:text-4xl">${texto(s.metricas?.empresas_participantes)}</dd>
        <dt class="text-xs text-white/70">empresas participantes</dt>
      </div>
      <div>
        <i data-lucide="graduation-cap" class="mx-auto h-7 w-7 text-white/70"></i>
        <dd class="mt-2 text-3xl font-bold sm:text-4xl">${texto(s.metricas?.carreras_cubiertas)}</dd>
        <dt class="text-xs text-white/70">carreras cubiertas</dt>
      </div>
      <div>
        <i data-lucide="file-check-2" class="mx-auto h-7 w-7 text-white/70"></i>
        <dd class="mt-2 text-3xl font-bold sm:text-4xl">${texto(s.metricas?.indice_transparencia)}%</dd>
        <dt class="text-xs text-white/70">información transparente</dt>
      </div>
      <div class="col-span-2 sm:col-span-1">
        <i data-lucide="eye" class="mx-auto h-7 w-7 text-white/70"></i>
        <dd class="mt-2 text-3xl font-bold sm:text-4xl">${texto(s.metricas?.vistas)}</dd>
        <dt class="text-xs text-white/70">visualizaciones</dt>
      </div>
    </dl>
  </div>
  <!-- Divisor curvo: granate → blanco -->
  <svg class="block w-full" style="height:clamp(40px,6vw,90px)" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true">
    <path fill="#ffffff" d="M0,80 C360,0 1080,0 1440,80 L1440,90 L0,90 Z"></path>
  </svg>
</section>

<!-- ===================================================================== -->
<!-- CATEGORÍAS — explora por tu área profesional                           -->
<!-- ===================================================================== -->
<section class="shell pb-14">
  <div class="flex items-end justify-between gap-4">
    <div>
      <h2 class="text-2xl font-bold text-slate-800">Explora por tu área profesional</h2>
      <p class="mt-1 text-slate-500">Oportunidades organizadas según tu formación en la UNSA.</p>
    </div>
    <a href="${texto(url({...s}, "usuarios:login"))}" class="whitespace-nowrap text-sm font-medium text-granate-700 hover:underline">Ver todas →</a>
  </div>
  <div class="mt-7 grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-7">
    ${repetir(s.categorias, (fila30, j30) => `
    <a href="${texto(url({...s, c: fila30}, "usuarios:login"))}"
       class="group rounded-2xl border border-slate-200 p-4 text-center transition hover:-translate-y-0.5 hover:border-granate-200 hover:shadow-md">
      <div class="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-granate-100 text-granate-700 transition group-hover:bg-granate-700 group-hover:text-white">
        <i data-lucide="${texto(fila30?.icono)}" class="w-5 h-5"></i>
      </div>
      <p class="mt-3 text-sm font-semibold leading-snug text-slate-800">${texto(fila30?.label)}</p>
      <p class="mt-0.5 text-xs text-slate-500">${texto(fila30?.conteo)} oportunidad${texto(pluralize(fila30?.conteo, "es"))}</p>
    </a>
    `)}
  </div>
</section>

<!-- ===================================================================== -->
<!-- OFERTAS RECIENTES — tabs + tarjetas con jerarquía y urgencia            -->
<!-- ===================================================================== -->
${(truth(s.destacadas)) ? `
<section class="bg-slate-50 py-14">
  <div class="shell">
    <div class="text-center">
      <h2 class="text-2xl font-bold text-slate-800">Convocatorias destacadas</h2>
      <p class="mt-1 text-slate-500">Las oportunidades más completas y vigentes. Ingresa para ver todas.</p>
    </div>

    <!-- Tabs (visuales; el listado completo requiere ingresar) -->
    <div class="mx-auto mt-6 flex w-max max-w-full flex-wrap justify-center gap-2 rounded-full bg-white p-1.5 shadow-sm ring-1 ring-slate-100">
      <span class="rounded-full bg-granate-700 px-4 py-1.5 text-sm font-medium text-white">Todas</span>
      <a href="${texto(url({...s}, "usuarios:login"))}" class="rounded-full px-4 py-1.5 text-sm font-medium text-slate-600 hover:bg-slate-100">Prácticas</a>
      <a href="${texto(url({...s}, "usuarios:login"))}" class="rounded-full px-4 py-1.5 text-sm font-medium text-slate-600 hover:bg-slate-100">Tiempo completo</a>
      <a href="${texto(url({...s}, "usuarios:login"))}" class="rounded-full px-4 py-1.5 text-sm font-medium text-slate-600 hover:bg-slate-100">Remoto</a>
    </div>

    <div class="mt-8 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
      ${repetir(s.destacadas, (fila52, j52) => `
      <article class="flex flex-col rounded-2xl border border-slate-200 bg-white p-5 transition hover:-translate-y-0.5 hover:shadow-md">
        <div class="flex items-start justify-between gap-3">
          <div class="flex min-w-0 items-center gap-3">
            ${(truth(fila52?.empresa?.logo_src)) ? `
            <img src="${texto(imagen(fila52?.empresa?.logo_src))}" alt="" class="h-12 w-12 shrink-0 rounded-lg border border-slate-200 object-cover">
            ` : `
            <span class="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-granate-100 text-lg font-bold text-granate-700">${texto(slice(predeterminado(fila52?.empresa?.nombre_comercial, fila52?.empresa?.razon_social), ":1"))}</span>
            `}
            <div class="min-w-0">
              <p class="truncate text-sm font-medium text-slate-600">${texto(fila52?.empresa)}</p>
              ${(truth(fila52?.empresa?.verificada)) ? `
              <span class="inline-flex items-center gap-1 text-xs text-exito"><i data-lucide="badge-check" class="w-3.5 h-3.5"></i> Empresa verificada</span>
              ` : ``}
            </div>
          </div>
          <div class="flex shrink-0 flex-col items-end gap-1">
            ${(truth(({first: j52 === 0, counter: j52 + 1})?.first)) ? `
            <span class="inline-flex items-center gap-1 rounded-full bg-dorado/15 px-2 py-0.5 text-[11px] font-semibold text-dorado"><i data-lucide="star" class="w-3 h-3"></i> Recomendada</span>
            ` : ``}
            ${(truth(fila52?.cierra_pronto)) ? `
            <span class="inline-flex items-center gap-1 rounded-full bg-peligro/10 px-2 py-0.5 text-[11px] font-semibold text-peligro"><i data-lucide="flame" class="w-3 h-3"></i> Urgente</span>
            ` : ``}
          </div>
        </div>

        <h3 class="mt-3 font-semibold leading-snug text-slate-800">${texto(fila52?.titulo)}</h3>

        <div class="mt-3 flex flex-wrap gap-2 text-xs">
          <span class="rounded-full bg-granate-50 px-2 py-0.5 text-granate-700">${texto(fila52?.get_tipo_display)}</span>
          ${(truth(fila52?.modalidad)) ? `<span class="rounded-full bg-slate-100 px-2 py-0.5 text-slate-600">${texto(fila52?.get_modalidad_display)}</span>` : ``}
          ${(truth(fila52?.ubicacion)) ? `<span class="inline-flex items-center gap-1 text-slate-500"><i data-lucide="map-pin" class="w-3.5 h-3.5"></i>${texto(fila52?.ubicacion)}</span>` : ``}
        </div>

        <div class="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-sm">
          ${((truth(fila52?.banda_salarial_min)) && (truth(fila52?.banda_salarial_max)) && (!truth(fila52?.salario_confidencial))) ? `
            <span class="inline-flex items-center gap-1.5 font-medium text-slate-700"><i data-lucide="wallet" class="w-4 h-4 text-granate-700"></i> S/ ${texto(decimalLocal(fila52?.banda_salarial_min))} – ${texto(decimalLocal(fila52?.banda_salarial_max))}</span>
          ` : (truth(fila52?.salario_confidencial)) ? `
            <span class="text-xs text-slate-400">Salario confidencial</span>
          ` : ``}
          ${(truth(fila52?.fecha_limite)) ? `
            <span class="inline-flex items-center gap-1.5 ${(truth(fila52?.cierra_pronto)) ? `font-medium text-peligro` : `text-slate-500`}">
              <i data-lucide="calendar-clock" class="w-4 h-4"></i>
              ${((local112_d) => `${(local112_d === 0) ? `Cierra hoy` : (local112_d === 1) ? `Cierra mañana` : (local112_d > 1) ? `Cierra en ${texto(local112_d)} días` : `Cerrada`}`)(fila52?.dias_para_cierre)}
            </span>
          ` : ``}
        </div>

        <div class="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-4">
          <span class="text-xs text-slate-400">Publicado hace ${texto(timesince(fila52?.fecha_publicacion ?? fila52?.creada_en))}</span>
          <a href="${texto(url({...s, c: fila52}, "usuarios:login"))}"
             class="inline-flex items-center gap-1.5 rounded-lg bg-granate-700 px-3.5 py-1.5 text-sm font-medium text-white hover:bg-granate-800">
            Ver oportunidad <i data-lucide="arrow-right" class="w-3.5 h-3.5"></i>
          </a>
        </div>
      </article>
      `)}
    </div>
  </div>
</section>
` : ``}

<!-- ===================================================================== -->
<!-- CÓMO FUNCIONA — 3 pasos                                                 -->
<!-- ===================================================================== -->
<section class="shell py-14">
  <h2 class="text-center text-2xl font-bold text-slate-800">Tu próxima oportunidad en 3 pasos</h2>
  <div class="mt-9 grid gap-6 sm:grid-cols-3">
    <div class="relative rounded-2xl border border-slate-200 p-6">
      <span class="absolute -top-3 left-6 flex h-7 w-7 items-center justify-center rounded-full bg-granate-700 text-sm font-bold text-white">1</span>
      <i data-lucide="user-plus" class="w-6 h-6 text-granate-700"></i>
      <h3 class="mt-3 font-semibold text-slate-800">Crea tu perfil</h3>
      <p class="mt-1 text-sm text-slate-500">Indica tu carrera y áreas de interés con tu cuenta UNSA.</p>
    </div>
    <div class="relative rounded-2xl border border-slate-200 p-6">
      <span class="absolute -top-3 left-6 flex h-7 w-7 items-center justify-center rounded-full bg-granate-700 text-sm font-bold text-white">2</span>
      <i data-lucide="filter" class="w-6 h-6 text-granate-700"></i>
      <h3 class="mt-3 font-semibold text-slate-800">Recibe lo relevante</h3>
      <p class="mt-1 text-sm text-slate-500">Convocatorias verificadas y filtradas según tu formación, sin saturación.</p>
    </div>
    <div class="relative rounded-2xl border border-slate-200 p-6">
      <span class="absolute -top-3 left-6 flex h-7 w-7 items-center justify-center rounded-full bg-granate-700 text-sm font-bold text-white">3</span>
      <i data-lucide="send" class="w-6 h-6 text-granate-700"></i>
      <h3 class="mt-3 font-semibold text-slate-800">Decide y postula</h3>
      <p class="mt-1 text-sm text-slate-500">Con información completa y transparente decides, y te conectamos con el canal oficial de la empresa para postular.</p>
    </div>
  </div>
</section>

<!-- ===================================================================== -->
<!-- MISIÓN / CONFIANZA — bloque granate intenso con divisores curvos        -->
<!-- ===================================================================== -->
<div class="bg-white">
  <svg class="block w-full" style="height:clamp(40px,6vw,90px)" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true">
    <path fill="#52151E" d="M0,10 C360,90 1080,90 1440,10 L1440,90 L0,90 Z"></path>
  </svg>
</div>
<section class="bg-granate-800 text-white">
  <div class="shell py-12">
    <div class="grid gap-10 lg:grid-cols-[0.85fr_1.15fr] lg:items-center">
      <div class="relative mx-auto max-w-sm">
        <div class="absolute -inset-3 rounded-3xl bg-white/5" aria-hidden="true"></div>
        <img src="${texto(estatico("img/campus.jpg"))}" alt="Campus de la Universidad Nacional de San Agustín"
             class="relative rounded-2xl shadow-2xl ring-1 ring-white/10">
      </div>
      <div>
        <h2 class="text-2xl font-bold sm:text-3xl">¿Por qué confiar en CONECTA UNSA?</h2>
        <p class="mt-2 max-w-2xl text-white/80">
          No somos un portal comercial: somos un servicio de tu universidad. La UNSA responde por cada
          convocatoria que publicamos.
        </p>
        <dl class="mt-7 grid gap-x-8 gap-y-6 sm:grid-cols-2">
          ${v_core_valor_granate({...s, icono: "shield-check", titulo: "Convocatorias verificadas", texto: "Validamos los datos de cada oferta antes de publicarla."})}
          ${v_core_valor_granate({...s, icono: "building-2", titulo: "Empresas validadas", texto: "Las empresas se registran y son revisadas por la institución."})}
          ${v_core_valor_granate({...s, icono: "lock", titulo: "Protección de datos", texto: "Tu información está protegida y no se comparte con terceros."})}
          ${v_core_valor_granate({...s, icono: "landmark", titulo: "Supervisión institucional", texto: "Reglas transparentes y auditables, bajo respaldo de la UNSA."})}
        </dl>
      </div>
    </div>
  </div>
</section>
<div class="bg-white">
  <svg class="block w-full rotate-180" style="height:clamp(40px,6vw,90px)" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true">
    <path fill="#52151E" d="M0,10 C360,90 1080,90 1440,10 L1440,90 L0,90 Z"></path>
  </svg>
</div>

<!-- ===================================================================== -->
<!-- TESTIMONIOS — historias de la comunidad                                 -->
<!-- DEMO: contenido representativo. Reemplazar por casos reales con          -->
<!-- consentimiento antes de producción (política de cifras honestas).        -->
<!-- ===================================================================== -->
<section class="shell pb-14">
  <h2 class="text-2xl font-bold text-slate-800">Historias de la comunidad UNSA</h2>
  <p class="mt-1 text-slate-500">Egresados que encontraron su oportunidad a través del servicio.</p>

  <div class="mt-8 grid gap-5 md:grid-cols-3">
    <figure class="flex flex-col rounded-2xl border border-slate-200 bg-white p-6">
      <div class="flex text-dorado" aria-hidden="true">
        <i data-lucide="star" class="w-4 h-4 fill-current"></i><i data-lucide="star" class="w-4 h-4 fill-current"></i><i data-lucide="star" class="w-4 h-4 fill-current"></i><i data-lucide="star" class="w-4 h-4 fill-current"></i><i data-lucide="star" class="w-4 h-4 fill-current"></i>
      </div>
      <blockquote class="mt-3 flex-1 text-sm text-slate-600">“Encontré mis prácticas en una empresa local en menos de dos semanas. Saber que la convocatoria estaba verificada por la UNSA me dio mucha tranquilidad.”</blockquote>
      <figcaption class="mt-4 flex items-center gap-3 border-t border-slate-100 pt-4">
        <span class="flex h-10 w-10 items-center justify-center rounded-full bg-granate-100 font-bold text-granate-700">LM</span>
        <span class="min-w-0">
          <span class="block truncate text-sm font-semibold text-slate-800">Lucía Mamani</span>
          <span class="block truncate text-xs text-slate-500">Ing. de Sistemas · Practicante en TI</span>
        </span>
      </figcaption>
    </figure>
    <figure class="flex flex-col rounded-2xl border border-slate-200 bg-white p-6">
      <div class="flex text-dorado" aria-hidden="true">
        <i data-lucide="star" class="w-4 h-4 fill-current"></i><i data-lucide="star" class="w-4 h-4 fill-current"></i><i data-lucide="star" class="w-4 h-4 fill-current"></i><i data-lucide="star" class="w-4 h-4 fill-current"></i><i data-lucide="star" class="w-4 h-4 fill-current"></i>
      </div>
      <blockquote class="mt-3 flex-1 text-sm text-slate-600">“Recibía demasiados correos en otros portales. Aquí solo me llegan oportunidades de mi área, con condiciones claras desde el inicio.”</blockquote>
      <figcaption class="mt-4 flex items-center gap-3 border-t border-slate-100 pt-4">
        <span class="flex h-10 w-10 items-center justify-center rounded-full bg-granate-100 font-bold text-granate-700">JQ</span>
        <span class="min-w-0">
          <span class="block truncate text-sm font-semibold text-slate-800">Jorge Quispe</span>
          <span class="block truncate text-xs text-slate-500">Contabilidad · Analista junior</span>
        </span>
      </figcaption>
    </figure>
    <figure class="flex flex-col rounded-2xl border border-slate-200 bg-white p-6">
      <div class="flex text-dorado" aria-hidden="true">
        <i data-lucide="star" class="w-4 h-4 fill-current"></i><i data-lucide="star" class="w-4 h-4 fill-current"></i><i data-lucide="star" class="w-4 h-4 fill-current"></i><i data-lucide="star" class="w-4 h-4 fill-current"></i><i data-lucide="star" class="w-4 h-4 fill-current"></i>
      </div>
      <blockquote class="mt-3 flex-1 text-sm text-slate-600">“El resumen semanal me mantiene al día sin entrar todos los días. Encontré mi primer empleo formal por una de esas convocatorias.”</blockquote>
      <figcaption class="mt-4 flex items-center gap-3 border-t border-slate-100 pt-4">
        <span class="flex h-10 w-10 items-center justify-center rounded-full bg-granate-100 font-bold text-granate-700">AC</span>
        <span class="min-w-0">
          <span class="block truncate text-sm font-semibold text-slate-800">Andrea Choque</span>
          <span class="block truncate text-xs text-slate-500">Psicología · Egresada contratada</span>
        </span>
      </figcaption>
    </figure>
  </div>
</section>

<!-- ===================================================================== -->
<!-- BENEFICIOS + NEWSLETTER (resumen semanal premium)                       -->
<!-- ===================================================================== -->
<section class="bg-slate-50 py-14">
  <div class="shell grid gap-8 lg:grid-cols-2">
    <div>
      <h2 class="text-2xl font-bold text-slate-800">Beneficios para ti</h2>
      <div class="mt-6 space-y-5">
        ${v_core_beneficio({...s, icono: "target", titulo: "Oportunidades relevantes", texto: "Solo lo relacionado con tu carrera y preferencias."})}
        ${v_core_beneficio({...s, icono: "clock", titulo: "Menos tiempo buscando empleo", texto: "Resúmenes periódicos y filtros que evitan el ruido."})}
        ${v_core_beneficio({...s, icono: "shield-check", titulo: "Convocatorias verificadas", texto: "Información validada antes de llegar a ti."})}
        ${v_core_beneficio({...s, icono: "building", titulo: "Conexión con empresas", texto: "Acceso directo a empleadores que confían en la UNSA."})}
      </div>
    </div>

    <div class="rounded-3xl bg-granate-700 p-8 text-white shadow-xl">
      <div class="flex items-center gap-3">
        <span class="flex h-11 w-11 items-center justify-center rounded-full bg-white/15"><i data-lucide="mail" class="w-6 h-6"></i></span>
        <div>
          <h3 class="text-xl font-bold">Recibe oportunidades seleccionadas para tu perfil</h3>
          <p class="text-sm text-white/70">Un resumen semanal, sin spam. Del ${texto(date(s.resumen?.desde, "j"))} al ${texto(date(s.resumen?.hasta, "j \\d\\e F"))}.</p>
        </div>
      </div>
      <dl class="mt-6 grid grid-cols-2 gap-4 text-center sm:grid-cols-4">
        <div><dd class="text-2xl font-bold">${texto(s.resumen?.nuevas)}</dd><dt class="text-xs text-white/70">nuevas convocatorias</dt></div>
        <div><dd class="text-2xl font-bold">${texto(s.resumen?.empresas)}</dd><dt class="text-xs text-white/70">empresas publicaron</dt></div>
        <div><dd class="text-2xl font-bold">${texto(s.resumen?.areas)}</dd><dt class="text-xs text-white/70">áreas profesionales</dt></div>
        <div><dd class="text-2xl font-bold">${texto(s.resumen?.vistas)}</dd><dt class="text-xs text-white/70">visualizaciones</dt></div>
      </dl>
      <a href="${texto(url({...s}, "usuarios:login"))}"
         class="mt-7 inline-flex w-full items-center justify-center gap-2 rounded-lg bg-white px-6 py-3 font-medium text-granate-700 hover:bg-white/90 sm:w-auto">
        Configurar mis preferencias <i data-lucide="sliders-horizontal" class="w-4 h-4"></i>
      </a>
      <p class="mt-3 text-xs text-white/60">Eliges tus áreas de interés al crear tu cuenta. Cancelas cuando quieras.</p>
    </div>
  </div>
</section>

<!-- ===================================================================== -->
<!-- CTA FINAL                                                                -->
<!-- ===================================================================== -->
<section class="shell py-16 text-center">
  <h2 class="text-2xl font-bold text-slate-800 sm:text-3xl">Tu próxima oportunidad te está esperando</h2>
  <p class="mx-auto mt-3 max-w-xl text-slate-500">Únete a la comunidad de egresados UNSA y accede a convocatorias verificadas alineadas con tu carrera.</p>
  <div class="mt-7 flex flex-col items-center justify-center gap-3 sm:flex-row">
    <a href="${texto(url({...s}, "usuarios:login"))}"
       class="inline-flex items-center justify-center gap-2 rounded-lg bg-granate-700 px-7 py-3 font-medium text-white hover:bg-granate-800">
      <i data-lucide="graduation-cap" class="w-4 h-4"></i> Crear mi cuenta de egresado
    </a>
    <a href="${texto(url({...s}, "empresas:registro"))}"
       class="inline-flex items-center justify-center gap-2 rounded-lg border border-slate-300 bg-white px-7 py-3 font-medium text-slate-700 hover:bg-slate-50">
      <i data-lucide="building-2" class="w-4 h-4"></i> Soy una empresa
    </a>
  </div>
</section>`;
}

// empresas/registro.html · content
export function v_empresas_registro_content(s) {
  return `<section class="max-w-3xl mx-auto px-4 py-10 sm:py-12">
  <a href="${texto(url({...s}, "core:home"))}" class="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-granate-700">
    <i data-lucide="arrow-left" class="w-4 h-4"></i> Volver al inicio
  </a>
  <h1 class="mt-3 text-2xl font-bold text-granate-700">Registrar empresa</h1>
  <p class="mt-2 text-sm text-slate-600">
    Completa los datos de tu empresa y del reclutador. Tu cuenta será
    <strong>verificada por la universidad</strong> antes de poder publicar convocatorias.
  </p>

  <div class="mt-5 flex items-start gap-3 rounded-xl border border-info/30 bg-info/5 p-4 text-sm text-slate-600">
    <i data-lucide="info" class="w-5 h-5 text-info shrink-0 mt-0.5"></i>
    <p>La verificación protege a los egresados frente a ofertas no fiables. Suele tomar
      1–2 días hábiles; te avisaremos por correo cuando tu cuenta esté activa.</p>
  </div>

  <form data-accion="registro-empresa" method="post" enctype="multipart/form-data" class="mt-8 space-y-10" novalidate>


    <fieldset>
      <legend class="text-lg font-semibold text-slate-800">Bloque A — Información de la empresa</legend>
      <div class="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-4">
        ${repetir(s.empresa_form, (fila6, j6) => `
        <div class="campo ${((fila6?.name === "descripcion") || (fila6?.name === "direccion")) ? `sm:col-span-2` : ``}">
          <label for="${texto(fila6?.id_for_label)}">${texto(fila6?.label)}</label>
          ${marca(fila6)}
          ${marca(fila6?.errors)}
        </div>
        `)}
      </div>
    </fieldset>

    <fieldset>
      <legend class="text-lg font-semibold text-slate-800">Bloque B — Reclutador y acceso</legend>
      <div class="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-4">
        ${repetir(s.reclutador_form, (fila22, j22) => `
        <div class="campo">
          <label for="${texto(fila22?.id_for_label)}">${texto(fila22?.label)}</label>
          ${marca(fila22)}
          ${marca(fila22?.errors)}
        </div>
        `)}
      </div>
    </fieldset>

    <button type="submit"
            class="inline-flex w-full sm:w-auto items-center justify-center gap-2 rounded-lg bg-granate-700 px-8 py-3 font-medium text-white hover:bg-granate-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-granate-700 focus-visible:ring-offset-2">
      <i data-lucide="building-2" class="w-4 h-4"></i> Enviar registro
    </button>
  </form>
</section>`;
}

// empresas/registro_exito.html · content
export function v_empresas_registro_exito_content(s) {
  return `<section class="max-w-lg mx-auto px-4 py-16 text-center">
  <div class="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-exito/10 text-exito">
    <i data-lucide="check-circle-2" class="w-9 h-9"></i>
  </div>

  <h1 class="mt-6 text-2xl font-bold text-slate-800">¡Registro enviado!</h1>
  <p class="mt-3 text-slate-600">
    Recibimos los datos de tu empresa. La <strong>Universidad la verificará</strong> antes de
    habilitar la publicación de convocatorias.
  </p>

  <div class="mt-6 rounded-xl border border-slate-200 bg-slate-50 p-5 text-left text-sm text-slate-600">
    <p class="font-medium text-slate-700">¿Qué sigue?</p>
    <ol class="mt-2 space-y-2 list-decimal pl-5">
      <li>El equipo de la Bolsa de Trabajo revisa tu RUC y datos.</li>
      <li>Puedes iniciar sesión y consultar el estado del registro. Tu empresa podrá publicar al quedar <strong>activa</strong>.</li>
      <li>Te avisaremos al correo del reclutador registrado.</li>
    </ol>
  </div>

  <div class="mt-8 flex flex-col sm:flex-row gap-3 justify-center">
    <a href="${texto(url({...s}, "usuarios:login"))}"
       class="inline-flex items-center justify-center gap-2 rounded-lg bg-granate-700 px-6 py-3 font-medium text-white hover:bg-granate-800">
      Ir a iniciar sesión <i data-lucide="arrow-right" class="w-4 h-4"></i>
    </a>
    <a href="${texto(url({...s}, "core:home"))}"
       class="inline-flex items-center justify-center gap-2 rounded-lg border border-slate-300 px-6 py-3 font-medium text-slate-700 hover:bg-slate-50">
      Volver al inicio
    </a>
  </div>
</section>`;
}
