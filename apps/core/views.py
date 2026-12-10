from django.contrib import messages
from django.views.decorators.http import require_http_methods, require_POST
from django.http import Http404
from django.shortcuts import redirect, render

from apps.convocatorias.aplicacion.consultas import NoEncontrada
from apps.convocatorias.aplicacion.moderacion import (
    TransicionInvalida, aprobar_lote as aplicar_aprobacion_lote, bandeja, revision,
)
from apps.usuarios.aplicacion.contratos import actor_autenticado
from apps.usuarios.decorators import admin_required
from conecta_unsa.composicion.moderacion import revisar
from conecta_unsa.composicion.portada import contexto_portada

REVISAR_CONVOCATORIA_URL = "core:revisar_convocatoria"


@require_http_methods(["GET"])
def home(request):
    """Landing pública institucional con métricas honestas (feature 09)."""
    return render(
        request,
        "core/home.html",
        contexto_portada(),
    )


@require_http_methods(["GET"])
def como_funciona(request):
    return render(request, "core/como_funciona.html")


@require_http_methods(["GET"])
def privacidad(request):
    return render(request, "core/privacidad.html")


@require_http_methods(["GET"])
def terminos(request):
    return render(request, "core/terminos.html")


@admin_required
@require_http_methods(["GET"])
def panel_admin(request):
    contexto = bandeja(
        actor_autenticado(request.user.pk),
        q=request.GET.get("q", "").strip(), filtro=request.GET.get("filtro") or "todas",
        orden=request.GET.get("orden") or "antiguedad",
    )
    return render(request, "core/panel_admin.html", contexto)


@admin_required
@require_POST
def aprobar_lote(request):
    try:
        ids = tuple(int(id_conv) for id_conv in request.POST.getlist("ids"))
    except ValueError:
        messages.error(request, "Identificadores de convocatoria inválidos.")
        return redirect(_destino_bandeja(request))
    resultado = aplicar_aprobacion_lote(actor_autenticado(request.user.pk), ids)
    aprobadas, omitidas = len(resultado["aprobados"]), len(resultado["omitidos"])
    if aprobadas and omitidas:
        messages.success(request, f"Se publicaron {aprobadas} convocatoria(s); {omitidas} omitida(s) por alertas.")
    elif aprobadas:
        messages.success(request, f"Se publicaron {aprobadas} convocatoria(s).")
    else:
        messages.info(request, "No se aprobó ninguna convocatoria (todas tenían alertas).")
    return redirect(_destino_bandeja(request))


def _destino_bandeja(request):
    """URL de retorno a la bandeja preservando filtro/búsqueda (`next` seguro)."""
    from django.urls import reverse
    from django.utils.http import url_has_allowed_host_and_scheme

    nxt = request.POST.get("next") or request.GET.get("next")
    if nxt and url_has_allowed_host_and_scheme(
        nxt, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return nxt
    return reverse("core:panel_admin")


@admin_required
@require_http_methods(["GET", "POST"])
def revisar_convocatoria(request, pk):
    actor = actor_autenticado(request.user.pk)
    try:
        if request.method == "GET":
            return render(request, "core/revisar.html", revision(actor, pk))
        accion = request.POST.get("accion")
        revisar(actor, pk, accion, request.POST.get("comentario", ""))
    except NoEncontrada as error:
        raise Http404("Convocatoria inexistente") from error
    except (ValueError, TransicionInvalida) as error:
        messages.error(request, str(error))
        return redirect(REVISAR_CONVOCATORIA_URL, pk=pk)

    mensajes = {
        "aprobar": "Convocatoria publicada.",
        "observar": "Convocatoria observada.",
        "rechazar": "Convocatoria rechazada.",
    }
    messages.success(request, mensajes[accion])
    return redirect(_destino_bandeja(request))
