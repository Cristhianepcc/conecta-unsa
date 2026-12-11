import { texto } from "./marcado.js";

// Contenido informativo y de ayuda de la aplicación.
const paginas = {
  "como-funciona": { titulo: "Cómo funciona", pintar: () => `<section class="max-w-3xl mx-auto px-4 py-12 prose prose-slate">
  <h1 class="text-2xl font-bold text-granate-700">Cómo funciona CONECTA UNSA</h1>
  <p class="mt-4 text-slate-600">CONECTA UNSA conecta a estudiantes y egresados de la UNSA con
    convocatorias verificadas y pertinentes, mediante reglas transparentes y auditables (sin IA).</p>
  <ol class="mt-6 space-y-4 text-slate-700 list-decimal pl-5">
    <li><strong>Ingresas con tu correo institucional</strong> y completas tu carrera y estado académico.</li>
    <li><strong>El sistema filtra por ley y por carrera</strong>: solo ves convocatorias para las que calificas.</li>
    <li><strong>Se ordenan por afinidad</strong> con tu perfil de talento, explicando el porqué.</li>
    <li><strong>Recibes un resumen semanal</strong> consolidado, sin saturación de correos.</li>
  </ol>
  <p class="mt-6 text-slate-600">Las empresas se registran por RUC, son verificadas por la
    universidad y publican convocatorias que pasan por un semáforo de confianza.</p>
</section>` },
  "privacidad": { titulo: "Política de privacidad", pintar: () => `<section class="max-w-3xl mx-auto px-4 py-12">
  <h1 class="text-2xl font-bold text-granate-700">Política de Privacidad</h1>
  <p class="mt-4 text-slate-600 text-sm">Conforme a la Ley N.° 29733 de Protección de Datos Personales del Perú.</p>
  <div class="mt-6 space-y-4 text-slate-700 text-sm">
    <p><strong>Tratamiento de datos.</strong> CONECTA UNSA trata tus datos personales con la
      finalidad de conectarte con convocatorias laborales y formativas pertinentes. El tratamiento
      requiere tu consentimiento informado, otorgado al completar tu perfil.</p>
    <p><strong>Control del titular.</strong> Puedes acceder, rectificar y eliminar tus datos, así
      como controlar qué credenciales son visibles y revocar tu credencial pública en cualquier momento.</p>
    <p><strong>Credencial pública.</strong> Es opt-in, no indexable por buscadores y accesible solo
      mediante el enlace que tú decides compartir.</p>
    <p><strong>No discriminación.</strong> Las convocatorias deben declarar el cumplimiento de la
      Ley 26772 (no discriminación).</p>
    <p class="text-slate-400">Documento base de demostración; el texto legal definitivo lo aprueba la universidad.</p>
  </div>
</section>` },
  "terminos": { titulo: "Términos y condiciones", pintar: () => `<section class="max-w-3xl mx-auto px-4 py-12">
  <h1 class="text-2xl font-bold text-granate-700">Términos y condiciones</h1>
  <div class="mt-6 space-y-4 text-slate-700 text-sm">
    <p><strong>Uso del portal.</strong> CONECTA UNSA es la bolsa de trabajo oficial de la
      Universidad Nacional de San Agustín de Arequipa. El acceso de la comunidad UNSA es con
      correo institucional; las empresas se registran y son verificadas por la universidad.</p>
    <p><strong>Convocatorias.</strong> Las empresas son responsables de la veracidad de la
      información publicada. La universidad revisa y puede observar o rechazar convocatorias que
      no cumplan la normativa (Leyes 31572, 30709, 26772, 29973).</p>
    <p><strong>Conducta.</strong> Está prohibido publicar ofertas discriminatorias o engañosas.</p>
    <p class="text-slate-400">Documento base de demostración; el texto definitivo lo aprueba la universidad.</p>
  </div>
</section>` },
};

export function informacion({ ruta }) {
  return paginas[ruta];
}

const pasos = [
  {"titulo": "Completa tu perfil", "texto": "Carrera, estado académico y credenciales: mientras más completo, mejores recomendaciones recibes."},
  {"titulo": "Revisa tus oportunidades", "texto": "El Panel ordena las convocatorias por afinidad con tu perfil y te explica el porqué de cada una."},
  {"titulo": "Guarda y postula", "texto": "Guarda las que te interesen y postula directo al medio de la empresa (enlace o correo)."},
  {"titulo": "Ajusta tus preferencias", "texto": "Marca tipos preferidos o silencia los que no te interesan y elige cada cuánto quieres tu resumen."},
];

const faqs = [
  {"q": "¿De dónde salen las convocatorias que veo?", "a": "Solo ves convocatorias verificadas y para las que calificas: el sistema filtra por ley y por tu carrera, y las ordena por afinidad. No hay publicidad ni ofertas sin revisar."},
  {"q": "¿Qué significa el % de compatibilidad?", "a": "Es una estimación explicable (sin IA) basada en tu carrera, estado y credenciales frente a lo que pide la convocatoria. Los chips de «¿por qué te la recomendamos?» muestran qué pesó."},
  {"q": "¿Qué es el semáforo de transparencia?", "a": "Mide cuánta información útil publicó la empresa (salario, modalidad, ubicación). Verde = alta transparencia; rojo = información mínima. Te ayuda a decidir con confianza."},
  {"q": "¿Cómo postulo a una oportunidad?", "a": "CONECTA no gestiona la selección. Al pulsar «Postular» te llevamos al medio que indicó la empresa: su sitio web o un correo con el asunto ya preparado para que adjuntes tu CV."},
  {"q": "¿Por qué no me llegan correos / me llegan muchos?", "a": "El resumen es un único correo consolidado. Ajusta la frecuencia (o desactívalo) en Mi perfil › Preferencias, y silencia ahí los tipos que no quieras recibir."},
  {"q": "¿Mis datos académicos son correctos y quién los ve?", "a": "Carrera y estado provienen del padrón institucional (solo lectura). Tu credencial pública solo muestra lo que tú decides compartir mediante su enlace verificable."},
];

export function ayuda() {
  return { titulo: "Ayuda", seccion: "ayuda", pintar: () => `<div class="max-w-3xl">

  <!-- ===== Guía rápida ===== -->
  <section class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
    <h2 class="text-base font-bold text-slate-900 flex items-center gap-2">
      <i data-lucide="rocket" class="w-4 h-4 text-granate-700"></i> Cómo aprovechar CONECTA UNSA
    </h2>
    <p class="mt-2 text-sm text-slate-500">Cuatro pasos para sacarle el máximo a tu cuenta.</p>
    <ol class="mt-5 space-y-4">
      ${pasos.map(({ titulo, texto: descripcion }, indice) => `<li class="flex items-start gap-3">
        <span class="shrink-0 h-7 w-7 rounded-full bg-granate-50 text-granate-700 grid place-items-center text-sm font-bold">${indice + 1}</span>
        <div>
          <p class="text-sm font-semibold text-slate-800">${texto(titulo)}</p>
          <p class="text-sm text-slate-600">${texto(descripcion)}</p>
        </div>
      </li>`).join("")}
    </ol>
    <div class="mt-5 flex flex-wrap gap-2">
      <a href="#/perfil" class="inline-flex items-center gap-1.5 rounded-xl bg-granate-700 px-4 py-2 text-sm font-semibold text-white hover:bg-granate-800">
        <i data-lucide="user-cog" class="w-4 h-4"></i> Completar mi perfil
      </a>
      <a href="#/feed" class="inline-flex items-center gap-1.5 rounded-xl border border-slate-300 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50">
        <i data-lucide="layout-dashboard" class="w-4 h-4"></i> Ver oportunidades
      </a>
    </div>
  </section>

  <!-- ===== Preguntas frecuentes ===== -->
  <section class="mt-6 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm" x-data="{ abierta: 0 }">
    <h2 class="text-base font-bold text-slate-900 flex items-center gap-2">
      <i data-lucide="help-circle" class="w-4 h-4 text-granate-700"></i> Preguntas frecuentes
    </h2>
    <div class="mt-4 divide-y divide-slate-100">
      ${faqs.map(({ q, a }, indice) => `<div class="py-1">
        <button type="button" @click="abierta = abierta === ${indice + 1} ? null : ${indice + 1}"
                class="flex w-full items-center justify-between gap-3 py-3 text-left"
                :aria-expanded="abierta === ${indice + 1}">
          <span class="text-sm font-medium text-slate-800">${texto(q)}</span>
          <i data-lucide="chevron-down" class="w-4 h-4 shrink-0 text-slate-400 transition-transform"
             :class="abierta === ${indice + 1} && 'rotate-180'"></i>
        </button>
        <div x-show="abierta === ${indice + 1}" x-transition x-cloak>
          <p class="pb-4 pr-7 text-sm text-slate-600 leading-relaxed">${texto(a)}</p>
        </div>
      </div>`).join("")}
    </div>
  </section>

  <!-- ===== Soporte ===== -->
  <section class="mt-6 rounded-2xl border border-granate-100 bg-granate-50/50 p-5 flex items-start gap-3">
    <span class="shrink-0 h-9 w-9 rounded-full bg-white text-granate-700 grid place-items-center">
      <i data-lucide="life-buoy" class="w-4 h-4"></i>
    </span>
    <div>
      <p class="text-sm font-semibold text-slate-800">¿Necesitas más ayuda?</p>
      <p class="text-sm text-slate-600">Escríbenos a
        <a href="mailto:bolsadetrabajo@unsa.edu.pe" class="font-medium text-granate-700 underline">bolsadetrabajo@unsa.edu.pe</a>.
        El equipo de la Bolsa de Trabajo UNSA te responderá.</p>
    </div>
  </section>
</div>` };
}
