from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.http import Http404
from django.shortcuts import redirect
from django.views.decorators.http import require_http_methods


class RedirectExterno(HttpResponseRedirect):
    """Redirección al medio de postulación: permite también mailto (Django bloquea mailto por defecto)."""

    allowed_schemes = ["http", "https", "mailto"]

from apps.usuarios.aplicacion.contratos import actor_autenticado
from .aplicacion.consultas import NoEncontrada, alternar_guardado, detalle, medio_postulacion

DETALLE_URL = "convocatorias:detalle"

@login_required
@require_http_methods(["GET"])
def postular(request, pk):
    """Registra la vista y redirige al medio de postulación externo (CA-3).

    La plataforma no gestiona la selección (decisión de la propuesta).
    """
    from urllib.parse import quote

    from django.utils.timezone import localdate

    try:
        destino, conv = medio_postulacion(actor_autenticado(request.user.pk), pk, localdate())
    except NoEncontrada as error:
        raise Http404("Convocatoria inexistente") from error
    if not destino:
        return redirect(DETALLE_URL, pk=pk)
    if conv.medio_es_correo:
        # Caso común: la empresa solo deja un correo para enviar el CV.
        # Abrimos un borrador con el asunto pre-llenado (adjuntar CV lo hace el postulante).
        asunto = quote(f"Postulación: {conv.titulo} — {conv.empresa}")
        cuerpo = quote(
            "Estimados,\n\nAdjunto mi CV para postular a esta convocatoria publicada en "
            "CONECTA UNSA.\n\nSaludos cordiales."
        )
        destino = f"mailto:{destino}?subject={asunto}&body={cuerpo}"
    return RedirectExterno(destino)


@login_required
@require_http_methods(["POST"])
def guardar(request, pk):
    """Guarda o quita la convocatoria de guardadas (CA-4)."""
    try:
        detalle(actor_autenticado(request.user.pk), pk)
    except NoEncontrada as error:
        raise Http404("Convocatoria inexistente") from error
    alternar_guardado(request.user.pk, pk)
    destino = request.POST.get("next")
    if destino:
        return redirect(destino)
    return redirect(DETALLE_URL, pk=pk)
