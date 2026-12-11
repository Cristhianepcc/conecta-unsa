import { texto, marca, truth, url, estatico, predeterminado, first, upper } from "./marcado.js";
import { v_notificaciones_campana } from "./componentes-vista.js";

// base.html · header
export function v_base_header(s) {
  return `<header class="sticky top-0 z-40 shadow-sm" x-data="{ open: false }">

    <!-- ===== Nivel 1: franja de utilidades / públicos (oscura) ===== -->

    <div class="hidden md:block bg-slate-900 text-slate-300 text-[13px]">
      <div class="shell flex h-9 items-center gap-5">
        <nav class="flex items-center gap-5" aria-label="Públicos">
          <a href="${texto(url({...s}, "usuarios:login"))}" class="hover:text-white">Egresados</a>
          <a href="${texto(url({...s}, "empresas:registro"))}" class="hover:text-white">Empresas</a>
          <a href="https://www.unsa.edu.pe" target="_blank" rel="noopener" class="inline-flex items-center gap-1 hover:text-white">
            Comunidad UNSA <i data-lucide="external-link" class="w-3 h-3"></i>
          </a>
        </nav>
        <nav class="ml-auto flex items-center gap-5" aria-label="Utilidades">
          <a href="${texto(url({...s}, "core:como_funciona"))}" class="hover:text-white">Ayuda</a>
          <a href="mailto:empleabilidad@unsa.edu.pe" class="hover:text-white">Contacto</a>
          <a href="${texto(url({...s}, "core:privacidad"))}" class="hover:text-white">Transparencia</a>
          <a href="${texto(url({...s}, "usuarios:login"))}" class="inline-flex items-center hover:text-white" aria-label="Buscar convocatorias">
            <i data-lucide="search" class="w-4 h-4"></i>
          </a>
        </nav>
      </div>
    </div>


    <!-- ===== Nivel 2: barra principal de marca + navegación (blanca) ===== -->
    <div class="bg-white border-b border-slate-200">
      <div class="shell flex h-16 items-center gap-4 lg:h-[4.5rem]">
        <!-- Lockup: logo institucional UNSA (colores naturales) + wordmark CONECTA UNSA -->
        <a href="${texto(url({...s}, "core:home"))}" class="flex items-center gap-3">
          <img src="${texto(estatico("img/LOGO_UNSA.png"))}" alt="Universidad Nacional de San Agustín de Arequipa" class="h-9 w-auto lg:h-10">
          <span class="leading-tight border-l border-slate-200 pl-3">
            <span class="block text-base font-bold tracking-tight text-slate-800 sm:text-lg">CONECTA <span class="text-granate-700">UNSA</span></span>
            <span class="hidden text-[11px] text-slate-400 sm:block">Comunicamos oportunidades, conectamos futuro.</span>
          </span>
        </a>


        <!-- Navegación de escritorio -->
        <nav class="ml-auto hidden items-center gap-1 md:flex" aria-label="Principal">
          <a href="${texto(url({...s}, "core:home"))}" class="rounded-lg px-3 py-2 text-[15px] font-medium ${(s.vn === "core:home") ? `bg-granate-50 text-granate-700` : `text-slate-600 hover:bg-slate-50 hover:text-granate-700`}">Inicio</a>
          <a href="${texto(url({...s}, "usuarios:login"))}" class="rounded-lg px-3 py-2 text-[15px] font-medium text-slate-600 hover:bg-slate-50 hover:text-granate-700">Convocatorias</a>
          <a href="${texto(url({...s}, "empresas:registro"))}" class="rounded-lg px-3 py-2 text-[15px] font-medium text-slate-600 hover:bg-slate-50 hover:text-granate-700">Empresas</a>
          <a href="${texto(url({...s}, "core:como_funciona"))}" class="rounded-lg px-3 py-2 text-[15px] font-medium ${(s.vn === "core:como_funciona") ? `bg-granate-50 text-granate-700` : `text-slate-600 hover:bg-slate-50 hover:text-granate-700`}">Cómo funciona</a>

          <span class="mx-2 h-6 w-px bg-slate-200"></span>

          ${(truth(s.user?.is_authenticated)) ? `
            ${v_notificaciones_campana({...s})}
            <a href="${texto(url({...s}, "usuarios:post_login"))}" class="rounded-lg px-3 py-2 text-[15px] font-medium text-slate-600 hover:bg-slate-50 hover:text-granate-700">Mi panel</a>
            <a href="${texto(url({...s}, "usuarios:logout"))}" class="inline-flex items-center gap-1.5 rounded-lg bg-granate-700 px-4 py-2 text-[15px] font-medium text-white hover:bg-granate-800">Salir</a>
          ` : `
            <a href="${texto(url({...s}, "usuarios:login"))}" class="inline-flex items-center gap-2 rounded-lg bg-granate-700 px-4 py-2 text-[15px] font-semibold text-white hover:bg-granate-800">
              <i data-lucide="log-in" class="w-4 h-4"></i> Iniciar sesión
            </a>
          `}
        </nav>

        <!-- Botón de menú móvil -->
        <button type="button" @click="open = !open" :aria-expanded="open" aria-controls="menu-movil"
                class="ml-auto inline-flex items-center justify-center rounded-lg p-2 text-slate-700 hover:bg-slate-100 md:hidden" aria-label="Abrir menú">
          <i data-lucide="menu" class="w-6 h-6" x-show="!open"></i>
          <i data-lucide="x" class="w-6 h-6" x-show="open" x-cloak></i>
        </button>

      </div>

      <!-- Panel de navegación móvil -->
      <div id="menu-movil" x-show="open" x-cloak x-transition.opacity class="border-t border-slate-200 md:hidden">
        <nav class="shell flex flex-col py-3 text-[15px]" aria-label="Principal (móvil)">
          <a href="${texto(url({...s}, "core:home"))}" class="rounded-lg px-3 py-2.5 font-medium text-slate-700 hover:bg-slate-50 hover:text-granate-700">Inicio</a>
          <a href="${texto(url({...s}, "usuarios:login"))}" class="rounded-lg px-3 py-2.5 font-medium text-slate-700 hover:bg-slate-50 hover:text-granate-700">Convocatorias</a>
          <a href="${texto(url({...s}, "empresas:registro"))}" class="rounded-lg px-3 py-2.5 font-medium text-slate-700 hover:bg-slate-50 hover:text-granate-700">Empresas</a>
          <a href="${texto(url({...s}, "core:como_funciona"))}" class="rounded-lg px-3 py-2.5 font-medium text-slate-700 hover:bg-slate-50 hover:text-granate-700">Cómo funciona</a>
          <a href="${texto(url({...s}, "core:como_funciona"))}" class="rounded-lg px-3 py-2.5 font-medium text-slate-700 hover:bg-slate-50 hover:text-granate-700">Ayuda</a>
          <div class="my-2 h-px bg-slate-200"></div>
          ${(truth(s.user?.is_authenticated)) ? `
            <a href="${texto(url({...s}, "usuarios:post_login"))}" class="rounded-lg px-3 py-2.5 font-medium text-slate-700 hover:bg-slate-50 hover:text-granate-700">Mi panel</a>
            <a href="${texto(url({...s}, "usuarios:logout"))}" class="mt-1 rounded-lg bg-granate-700 px-3 py-2.5 text-center font-semibold text-white">Salir</a>
          ` : `
            <a href="${texto(url({...s}, "usuarios:login"))}" class="mt-1 inline-flex items-center justify-center gap-2 rounded-lg bg-granate-700 px-3 py-2.5 font-semibold text-white">
              <i data-lucide="log-in" class="w-4 h-4"></i> Iniciar sesión
            </a>
          `}
        </nav>
      </div>
    </div>
  </header>`;
}

// base.html · footer
export function v_base_footer(s) {
  return `<footer class="bg-granate-900 text-white/80 mt-12">
    <div class="shell py-12 grid gap-8 sm:grid-cols-2 lg:grid-cols-4 text-sm">
      <div class="lg:col-span-2">
        <div class="flex items-center gap-3">
          <span class="inline-flex items-center bg-white rounded-md px-2 py-1">
            <img src="${texto(estatico("img/LOGO_UNSA.png"))}" alt="UNSA" class="h-7 w-auto">
          </span>
          <span class="font-bold text-white text-base">CONECTA <span class="text-white">UNSA</span></span>
        </div>
        <p class="mt-3 max-w-sm text-white/70">
          Servicio institucional de comunicación y acceso a oportunidades laborales para
          estudiantes y egresados de la Universidad Nacional de San Agustín de Arequipa.
        </p>
        <p class="mt-3 text-white/50 text-xs">Software público · Sin IA · Reglas transparentes y auditables.</p>
      </div>
      <nav aria-label="Enlaces">
        <p class="text-white font-semibold">Enlaces</p>
        <ul class="mt-3 space-y-2">
          <li><a href="${texto(url({...s}, "core:home"))}" class="hover:text-white">Inicio</a></li>
          <li><a href="${texto(url({...s}, "usuarios:login"))}" class="hover:text-white">Convocatorias</a></li>
          <li><a href="${texto(url({...s}, "core:como_funciona"))}" class="hover:text-white">Sobre CONECTA UNSA</a></li>
          <li><a href="${texto(url({...s}, "core:como_funciona"))}" class="hover:text-white">Ayuda</a></li>
        </ul>
      </nav>
      <nav aria-label="Información">
        <p class="text-white font-semibold">Información</p>
        <ul class="mt-3 space-y-2">
          <li><a href="${texto(url({...s}, "core:privacidad"))}" class="hover:text-white">Política de privacidad</a></li>
          <li><a href="${texto(url({...s}, "core:terminos"))}" class="hover:text-white">Términos de uso</a></li>
          <li><a href="${texto(url({...s}, "core:como_funciona"))}" class="hover:text-white">Transparencia del servicio</a></li>
          <li><a href="mailto:empleabilidad@unsa.edu.pe" class="hover:text-white">Contacto institucional</a></li>
        </ul>
      </nav>
    </div>
    <div class="border-t border-white/10">
      <div class="shell py-5 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs text-white/50">
        <p>© 2026 Universidad Nacional de San Agustín de Arequipa. Todos los derechos reservados.</p>

        <nav class="flex items-center gap-1" aria-label="Redes sociales de la UNSA">
          <a href="https://www.unsa.edu.pe" target="_blank" rel="noopener" aria-label="Facebook de la UNSA"
             class="p-1.5 rounded hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white/40"><i data-lucide="facebook" class="w-4 h-4"></i></a>
          <a href="https://www.unsa.edu.pe" target="_blank" rel="noopener" aria-label="Instagram de la UNSA"
             class="p-1.5 rounded hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white/40"><i data-lucide="instagram" class="w-4 h-4"></i></a>
          <a href="https://www.unsa.edu.pe" target="_blank" rel="noopener" aria-label="YouTube de la UNSA"
             class="p-1.5 rounded hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white/40"><i data-lucide="youtube" class="w-4 h-4"></i></a>
          <a href="https://www.unsa.edu.pe" target="_blank" rel="noopener" aria-label="LinkedIn de la UNSA"
             class="p-1.5 rounded hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white/40"><i data-lucide="linkedin" class="w-4 h-4"></i></a>
        </nav>
      </div>
    </div>
  </footer>`;
}

// dashboard_base.html · content
export function v_dashboard_base_content(s) {
  return `<div class="min-h-screen flex bg-slate-50" x-data="{ sb: false }" @keydown.escape.window="sb=false">

  <!-- Overlay móvil -->
  <div x-show="sb" x-cloak @click="sb=false"
       class="fixed inset-0 z-30 bg-black/40 lg:hidden"></div>

  <!-- Sidebar -->
  <aside id="menu-panel" x-cloak
         :class="sb ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'"
         class="fixed lg:sticky lg:top-0 lg:h-screen z-40 inset-y-0 left-0 w-64 shrink-0 bg-white border-r border-slate-200
                flex flex-col transition-transform duration-200">
    <!-- Marca -->
    <div class="h-16 flex items-center gap-2.5 px-5 border-b border-slate-200">
      <img src="${texto(estatico("img/LOGO_UNSA.png"))}" alt="UNSA" class="h-8 w-auto">
      <span class="leading-tight">
        <span class="block text-sm font-bold tracking-tight text-slate-800">CONECTA <span class="text-granate-700">UNSA</span></span>
      </span>
    </div>

    <nav class="flex-1 overflow-y-auto py-4 px-3 space-y-1 text-sm" aria-label="Menú">
      ${marca(s.html_sidebar_items)}
    </nav>

    <!-- Bloque promocional -->
    <div class="p-3">
      <div class="rounded-xl bg-granate-800 text-white p-4">
        <div class="flex items-center gap-2">
          <span class="inline-flex items-center bg-white rounded-md px-1.5 py-1">
            <img src="${texto(estatico("img/LOGO_UNSA.png"))}" alt="" class="h-5 w-auto">
          </span>
          <span class="text-sm font-bold">CONECTA UNSA</span>
        </div>
        <p class="mt-2 text-xs text-white/70 leading-relaxed">
          ${marca(s.html_sidebar_promo)}
        </p>
      </div>
      <a href="${texto(url({...s}, "usuarios:logout"))}"
         class="mt-2 flex items-center gap-3 px-3 py-2 rounded-lg text-slate-500 hover:bg-slate-100 hover:text-granate-700 text-sm">
        <i data-lucide="log-out" class="w-4 h-4"></i> Cerrar sesión
      </a>
    </div>
  </aside>

  <!-- Columna principal -->
  <div class="flex-1 flex flex-col min-w-0">
    <!-- Topbar -->
    <header class="h-16 bg-white border-b border-slate-200 flex items-center gap-3 px-4 sm:px-6 sticky top-0 z-20">
      <button type="button" @click="sb=!sb" :aria-expanded="sb" aria-controls="menu-panel" class="lg:hidden text-slate-500" aria-label="Abrir menú">
        <i data-lucide="menu" class="w-6 h-6"></i>
      </button>
      <h1 class="text-base sm:text-lg font-semibold text-slate-800 truncate min-w-0">
        ${marca(s.html_dashboard_title)}
      </h1>
      <div class="ml-auto flex items-center gap-3 sm:gap-4">
        ${marca(s.html_topbar_actions)}
        ${v_notificaciones_campana({...s})}
        <div class="flex items-center gap-2.5">
          <span class="text-right hidden sm:block leading-tight">
            <span class="block text-sm font-medium text-slate-700">${texto(predeterminado(s.request?.user?.get_full_name, s.request?.user?.email))}</span>
            <span class="block text-xs text-slate-400">${marca(s.html_user_role)}</span>
          </span>
          <span class="h-9 w-9 shrink-0 rounded-full bg-granate-100 text-granate-700 grid place-items-center font-semibold text-sm">
            ${texto(upper(first(predeterminado(s.request?.user?.get_full_name, s.request?.user?.email))))}
          </span>
        </div>
      </div>
    </header>

    <main id="contenido-dash" tabindex="-1" class="flex-1 p-4 sm:p-6 lg:p-8">
      ${marca(s.html_dashboard_content)}
    </main>
  </div>
</div>`;
}

// usuarios/credencial_publica.html · header
export function v_usuarios_credencial_publica_header(s) {
  return `<header class="bg-white border-b border-slate-200 sticky top-0 z-30">
  <div class="max-w-[1200px] mx-auto px-4 sm:px-6 h-16 flex items-center gap-3">
    <a href="${texto(url({...s}, "core:home"))}" class="flex items-center gap-2.5">
      <img src="${texto(estatico("img/LOGO_UNSA.png"))}" alt="UNSA" class="h-8 w-auto">
      <span class="font-bold text-sm text-slate-800">CONECTA <span class="text-granate-700">UNSA</span></span>
    </a>
    <span class="ml-auto inline-flex items-center gap-1.5 rounded-full bg-exito/10 text-exito text-sm font-semibold px-3 py-1.5">
      <i data-lucide="${s.talento?.identidad_verificada ? "badge-check" : "badge"}" class="w-4 h-4"></i> Credencial ${s.talento?.identidad_verificada ? "verificada" : "publicada"}
    </span>
  </div>
</header>`;
}

// usuarios/credencial_publica.html · footer
export function v_usuarios_credencial_publica_footer(s) {
  return `<footer class="bg-gradient-to-r from-granate-900 to-granate-800 text-white/70 mt-12 no-print">
  <div class="max-w-[1200px] mx-auto px-4 sm:px-6 py-5 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs">
    <p>© 2026 Universidad Nacional de San Agustín de Arequipa · Bolsa de Trabajo</p>
    <div class="flex items-center gap-4">
      <a href="${texto(url({...s}, "core:privacidad"))}" class="hover:text-white">Privacidad</a>
      <a href="${texto(url({...s}, "core:terminos"))}" class="hover:text-white">Términos</a>
      <a href="${texto(url({...s}, "core:home"))}" class="hover:text-white">CONECTA UNSA</a>
    </div>
  </div>
</footer>`;
}
