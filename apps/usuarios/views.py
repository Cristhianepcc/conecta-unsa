"""Vistas de autenticación (02) y perfil/credencial (07)."""

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from apps.taxonomia.aplicacion.catalogo import carrera_activa_por_nombre, carreras_activas, carreras_por_ids

from .aplicacion.preferencias import guardar_preferencias
from .decorators import egresado_required
from .forms import (
    CompletarPerfilForm,
    CredencialForm,
    PreferenciasForm,
)
from .models import FUENTE_AUTODECLARADO, PerfilTalento
from .services import (
    activar_credencial_publica,
    asegurar_perfil,
    asegurar_perfil_talento,
    completitud_perfil,
    registrar_consentimiento,
    resolver_rol_y_destino,
    revocar_credencial_publica,
)

POST_LOGIN_URL = "usuarios:post_login"
PERFIL_URL = "usuarios:perfil"


# --- 02 Autenticación -------------------------------------------------------
@require_http_methods(["GET"])
def login_view(request):
    """Pantalla de login con las 2 puertas (login.png)."""
    if request.user.is_authenticated:
        return redirect(POST_LOGIN_URL)
    return render(
        request,
        "usuarios/login.html",
        {"form_empresa": AuthenticationForm(), "demo_mode": settings.DEMO_MODE},
    )


@require_http_methods(["GET"])
def demo_login(request, rol):
    """Acceso directo a un dashboard para la DEMO (sin Google). Solo con DEMO_MODE=True.

    ⚠️ Inseguro a propósito: existe únicamente para que el jurado vea los flujos de
    egresado y administrativo. En producción real se apaga con DEMO_MODE=False.
    """
    if not settings.DEMO_MODE:
        raise Http404("Disponible solo en modo demo.")

    user_model = get_user_model()
    if rol == "egresado":
        user, _ = user_model.objects.get_or_create(
            username="demo_egresado",
            defaults={"email": "demo.egresado@unsa.edu.pe",
                      "first_name": "Demo", "last_name": "Egresado"},
        )
        perfil = asegurar_perfil(user)
        perfil.perfil_completo = True
        perfil.consentimiento_datos = True
        perfil.save()
        talento = asegurar_perfil_talento(user)
        if not talento.carrera_id:
            carrera = carrera_activa_por_nombre("Ingeniería Industrial")
            if carrera is None:
                carrera = next(iter(carreras_activas()), None)
            talento.carrera_id = carrera.id if carrera else None
            talento.estado_academico = "egresado"
            talento.save()
    elif rol == "admin":
        from apps.core.models import AdminAllowlist
        from .services import resolver_rol

        email = "demo.admin@unsa.edu.pe"
        AdminAllowlist.objects.get_or_create(email=email, defaults={"nota": "Admin demo"})
        user, _ = user_model.objects.get_or_create(
            username="demo_admin",
            defaults={"email": email, "first_name": "Demo", "last_name": "Admin"},
        )
        resolver_rol(user)  # la allowlist lo promueve a admin
    else:
        raise Http404("Rol de demo no válido.")

    auth_login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    return redirect(POST_LOGIN_URL)


@require_http_methods(["POST"])
def login_empresa(request):
    """Puerta 'Soy empresa': autenticación por usuario/contraseña (auth-roles.md §2)."""
    form = AuthenticationForm(request, data=request.POST)
    if form.is_valid():
        auth_login(request, form.get_user())
        return redirect(POST_LOGIN_URL)
    # Error contextual dentro de la pestaña «Soy empresa», no como banner global.
    return render(
        request,
        "usuarios/login.html",
        {
            "form_empresa": form,
            "puerta_inicial": "empresa",
            "error_empresa": "Usuario o contraseña incorrectos.",
            "demo_mode": settings.DEMO_MODE,
        },
    )


@login_required
@require_http_methods(["GET"])
def post_login(request):
    """Destino tras autenticar: enruta según rol (identidad, no pestaña)."""
    return redirect(resolver_rol_y_destino(request.user))


@require_http_methods(["GET", "POST"])
def logout_view(request):
    auth_logout(request)
    return redirect("core:home")


@login_required
@require_http_methods(["GET", "POST"])
def completar_perfil(request):
    """Primer ingreso del egresado: identidad académica + consentimiento (CA-1 / CA-6).

    Interoperabilidad (Eje 2): si el DNI valida contra el padrón UNSA, la carrera y
    el estado académico se toman del resultado verificado (solo lectura). Si no, el
    egresado los autodeclara. El servidor revalida el DNI: no confía en el cliente.
    """
    from apps.integraciones.padron import consultar_dni
    perfil = asegurar_perfil(request.user)
    talento = asegurar_perfil_talento(request.user)
    if request.method == "POST":
        form = CompletarPerfilForm(request.POST)
        if form.is_valid():
            respuesta = _guardar_perfil_completado(
                request, form, perfil, talento, consultar_dni
            )
            if respuesta:
                return respuesta
    else:
        form = CompletarPerfilForm(
            initial={"carrera": talento.carrera_id, "estado_academico": talento.estado_academico}
        )
    return render(request, "usuarios/completar_perfil.html", {"form": form})


def _guardar_perfil_completado(request, form, perfil, talento, consultar_dni):
    dni = (form.cleaned_data.get("dni") or "").strip()
    resultado = consultar_dni(dni) if dni else None

    if resultado is not None:
        talento.carrera_id = resultado.carrera_id
        talento.estado_academico = resultado.estado_academico
        talento.dni = dni
        talento.identidad_verificada = True
    else:
        carrera = form.cleaned_data.get("carrera")
        estado = form.cleaned_data.get("estado_academico")
        if not carrera or not estado:
            messages.error(
                request,
                "Valida tu DNI con la UNSA o indica tu carrera y estado académico.",
            )
            return render(
                request,
                "usuarios/completar_perfil.html",
                {"form": form},
            )
        talento.carrera_id = carrera
        talento.estado_academico = estado
        talento.dni = dni or ""
        talento.identidad_verificada = False

    talento.save(
        update_fields=["carrera_id", "estado_academico", "dni", "identidad_verificada"]
    )
    registrar_consentimiento(
        perfil,
        matching=form.cleaned_data.get("consentimiento_matching", False),
    )
    if form.cleaned_data.get("consentimiento_credencial_publica"):
        activar_credencial_publica(talento)
    perfil.perfil_completo = True
    perfil.save(update_fields=["perfil_completo"])
    messages.success(request, "¡Perfil activado! Bienvenido a CONECTA UNSA.")
    return redirect("usuarios:dashboard")


@egresado_required
def dashboard(request):
    """Dashboard del egresado: feed pertinente ordenado + resumen + campana (feature 10)."""
    from apps.matching.services import feed as matching_feed

    from collections import Counter

    from apps.convocatorias.interacciones import guardadas_de, ids_guardadas
    from apps.core import constants
    from apps.matching.services import compatibilidad

    talento = asegurar_perfil_talento(request.user)
    full = matching_feed(request.user)  # [(conv, puntaje, motivos)] ordenado por afinidad

    # Filtro por tipo + orden (chips estables sobre el conjunto completo).
    labels = dict(constants.TIPOS_CONVOCATORIA)
    conteo = Counter(it[0].tipo for it in full)
    tipos_presentes = [
        {"value": v, "label": labels.get(v, v), "n": n} for v, n in conteo.most_common()
    ]

    tipo = request.GET.get("tipo") or ""
    orden = request.GET.get("orden") or "afinidad"
    seleccion = [it for it in full if it[0].tipo == tipo] if tipo else list(full)
    if orden == "reciente":
        seleccion.sort(key=lambda it: it[0].creada_en, reverse=True)
    elif orden == "transparencia":
        seleccion.sort(key=lambda it: it[0].transparencia_pct, reverse=True)

    # Enriquecer con compatibilidad (% match) + chips de recomendación.
    items = []
    for conv, _puntaje, _motivos in seleccion:
        pct, chips = compatibilidad(request.user, conv)
        items.append({"conv": conv, "match": pct, "chips": chips})

    return render(
        request,
        "usuarios/dashboard.html",
        {
            "items": items,
            "talento": talento,
            "carrera": carreras_por_ids([talento.carrera_id]).get(talento.carrera_id),
            "total": len(items),
            "tipo": tipo,
            "orden": orden,
            "tipos_presentes": tipos_presentes,
            "completitud": completitud_perfil(talento),
            "guardadas_ids": ids_guardadas(request.user),
            # "Tu actividad" (sección inferior compacta)
            "n_guardadas": guardadas_de(request.user).count(),
            "resumen_n": len(full),
        },
    )


def _items_con_match(usuario, convocatorias):
    """Construye items {conv, match, chips} para reusar la tarjeta de oportunidad."""
    from apps.matching.services import compatibilidad

    items = []
    for conv in convocatorias:
        pct, chips = compatibilidad(usuario, conv)
        items.append({"conv": conv, "match": pct, "chips": chips})
    return items


@egresado_required
def guardadas(request):
    from apps.convocatorias.interacciones import guardadas_de, ids_guardadas

    return render(
        request,
        "usuarios/guardadas.html",
        {
            "items": _items_con_match(request.user, guardadas_de(request.user)),
            "guardadas_ids": ids_guardadas(request.user),
        },
    )


@egresado_required
def historial(request):
    from apps.convocatorias.interacciones import historial_de, ids_guardadas

    return render(
        request,
        "usuarios/historial.html",
        {
            "items": _items_con_match(request.user, historial_de(request.user)),
            "guardadas_ids": ids_guardadas(request.user),
        },
    )


@egresado_required
def ayuda(request):
    """Centro de ayuda del egresado: guía rápida + preguntas frecuentes."""
    pasos = [
        {"titulo": "Completa tu perfil",
         "texto": "Carrera, estado académico y credenciales: mientras más completo, mejores recomendaciones recibes."},
        {"titulo": "Revisa tus oportunidades",
         "texto": "El Panel ordena las convocatorias por afinidad con tu perfil y te explica el porqué de cada una."},
        {"titulo": "Guarda y postula",
         "texto": "Guarda las que te interesen y postula directo al medio de la empresa (enlace o correo)."},
        {"titulo": "Ajusta tus preferencias",
         "texto": "Marca tipos preferidos o silencia los que no te interesan y elige cada cuánto quieres tu resumen."},
    ]
    faqs = [
        {"q": "¿De dónde salen las convocatorias que veo?",
         "a": "Solo ves convocatorias verificadas y para las que calificas: el sistema filtra por ley y por tu carrera, "
              "y las ordena por afinidad. No hay publicidad ni ofertas sin revisar."},
        {"q": "¿Qué significa el % de compatibilidad?",
         "a": "Es una estimación explicable (sin IA) basada en tu carrera, estado y credenciales frente a lo que pide la "
              "convocatoria. Los chips de «¿por qué te la recomendamos?» muestran qué pesó."},
        {"q": "¿Qué es el semáforo de transparencia?",
         "a": "Mide cuánta información útil publicó la empresa (salario, modalidad, ubicación). Verde = alta transparencia; "
              "rojo = información mínima. Te ayuda a decidir con confianza."},
        {"q": "¿Cómo postulo a una oportunidad?",
         "a": "CONECTA no gestiona la selección. Al pulsar «Postular» te llevamos al medio que indicó la empresa: su sitio "
              "web o un correo con el asunto ya preparado para que adjuntes tu CV."},
        {"q": "¿Por qué no me llegan correos / me llegan muchos?",
         "a": "El resumen es un único correo consolidado. Ajusta la frecuencia (o desactívalo) en Mi perfil › Preferencias, "
              "y silencia ahí los tipos que no quieras recibir."},
        {"q": "¿Mis datos académicos son correctos y quién los ve?",
         "a": "Carrera y estado provienen del padrón institucional (solo lectura). Tu credencial pública solo muestra lo que "
              "tú decides compartir mediante su enlace verificable."},
    ]
    return render(request, "usuarios/ayuda.html", {"pasos": pasos, "faqs": faqs})


# --- 07 Perfil de talento y credenciales ------------------------------------
def _guardar_preferencias(request, pref_form):
    from apps.core import constants

    preferidos = []
    silenciados = []
    for value, _label in constants.TIPOS_CONVOCATORIA:
        estado = request.POST.get(f"tipo_{value}", "normal")
        if estado == "preferido":
            preferidos.append(value)
        elif estado == "silenciado":
            silenciados.append(value)
    datos = pref_form.cleaned_data
    guardar_preferencias(
        pref_form.instance.pk, carrera_id=datos["carrera"], estado_academico=datos["estado_academico"],
        carreras_extra_ids=datos["carreras_extra"], frecuencia=datos["frecuencia"],
        tipos_preferidos=preferidos, categorias_silenciadas=silenciados,
    )
    messages.success(request, "Preferencias guardadas.")
    return redirect(PERFIL_URL)


def _agregar_credencial(request, cred_form, talento):
    credencial = cred_form.save(commit=False)
    credencial.perfil = talento
    credencial.fuente = FUENTE_AUTODECLARADO
    credencial.save()
    messages.success(request, "Credencial agregada.")
    return redirect(PERFIL_URL)


def _tipos_estado(talento):
    from apps.core import constants

    preferidos = talento.tipos_preferidos or []
    silenciados = talento.categorias_silenciadas or []
    return [
        {
            "value": value,
            "label": label,
            "estado": (
                "preferido"
                if value in preferidos
                else "silenciado"
                if value in silenciados
                else "normal"
            ),
        }
        for value, label in constants.TIPOS_CONVOCATORIA
    ]


@egresado_required
@require_http_methods(["GET", "POST"])
def perfil(request):
    """Edita preferencias y administra credenciales autodeclaradas (CA-2/CA-4)."""
    from apps.core import constants

    talento = asegurar_perfil_talento(request.user)

    if request.method == "POST" and "guardar_preferencias" in request.POST:
        pref_form = PreferenciasForm(request.POST, instance=talento)
        if pref_form.is_valid():
            respuesta = _guardar_preferencias(request, pref_form)
            if respuesta:
                return respuesta
    else:
        pref_form = PreferenciasForm(instance=talento)

    cred_form = CredencialForm()
    if request.method == "POST" and "agregar_credencial" in request.POST:
        cred_form = CredencialForm(request.POST)
        if cred_form.is_valid():
            return _agregar_credencial(request, cred_form, talento)

    tipos_estado = _tipos_estado(talento)

    return render(
        request,
        "usuarios/perfil.html",
        {
            "talento": talento,
            "carrera": carreras_por_ids([talento.carrera_id]).get(talento.carrera_id),
            "pref_form": pref_form,
            "cred_form": cred_form,
            "credenciales": talento.credenciales.all(),
            "completitud": completitud_perfil(talento),
            "tipos_estado": tipos_estado,
        },
    )


@egresado_required
@require_http_methods(["GET", "POST"])
def eliminar_credencial(request, credencial_id):
    """Elimina una credencial autodeclarada (las verificadas son solo lectura, CA-3)."""
    talento = asegurar_perfil_talento(request.user)
    credencial = get_object_or_404(talento.credenciales, pk=credencial_id)
    if not credencial.editable:
        messages.error(request, "Las credenciales verificadas no se pueden editar ni eliminar.")
    elif request.method == "POST":
        credencial.delete()
        messages.success(request, "Credencial eliminada.")
    return redirect(PERFIL_URL)


@egresado_required
@require_http_methods(["GET", "POST"])
def credencial_config(request):
    """Activa / revoca la credencial pública y controla su visibilidad (CA-5/CA-7)."""
    talento = asegurar_perfil_talento(request.user)
    if request.method == "POST":
        accion = request.POST.get("accion")
        if accion == "activar":
            slug = activar_credencial_publica(talento)
            messages.success(request, f"Credencial pública activada: /credencial/{slug}")
        elif accion == "revocar":
            revocar_credencial_publica(talento)
            messages.info(request, "Credencial pública revocada.")
        return redirect("usuarios:credencial_config")
    return render(
        request,
        "usuarios/credencial_config.html",
        {
            "talento": talento,
            "visibles": talento.credenciales.filter(visible_para_empresas=True),
            "ocultas": talento.credenciales.filter(visible_para_empresas=False).count(),
        },
    )


# Ícono Lucide por tipo de credencial (página pública de credencial).
ICONOS_CREDENCIAL = {
    "idioma": "languages",
    "tesis": "file-text",
    "articulo": "file-text",
    "voluntariado": "heart-handshake",
    "representacion": "users",
    "practica_convalidada": "briefcase",
    "beca": "award",
    "olimpiada": "trophy",
    "intercambio": "globe",
    "incubadora_jaku": "rocket",
    "taller": "graduation-cap",
    "evento": "calendar-days",
}


@require_http_methods(["GET"])
def credencial_publica(request, slug):
    """Carta de presentación pública verificable: solo lectura, noindex, sin features sociales (CA-6)."""
    import io

    import segno
    from django.urls import reverse
    from django.utils.safestring import mark_safe

    talento = get_object_or_404(PerfilTalento, cred_slug=slug, cred_activa=True)
    credenciales = [
        {"obj": c, "icono": ICONOS_CREDENCIAL.get(c.tipo, "badge-check")}
        for c in talento.credenciales.filter(visible_para_empresas=True)
    ]

    url_abs = request.build_absolute_uri(
        reverse("usuarios:credencial_publica", args=[slug])
    )
    buff = io.BytesIO()
    segno.make(url_abs, error="m").save(
        buff, kind="svg", scale=4, border=0, dark="#0F172A", xmldecl=False
    )
    qr_svg = mark_safe(buff.getvalue().decode())

    response = render(
        request,
        "usuarios/credencial_publica.html",
        {
            "talento": talento,
            "carrera": carreras_por_ids([talento.carrera_id]).get(talento.carrera_id),
            "credenciales": credenciales,
            "qr_svg": qr_svg,
            "codigo": slug.upper(),
            "url_publica": url_abs,
            "verificada_en": talento.actualizado_en,
        },
    )
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response
