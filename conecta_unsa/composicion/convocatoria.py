from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from apps.convocatorias.aplicacion.consultas import (
    NoEncontrada, carreras_de_ficha, detalle, ids_guardados, registrar_vista,
)
from apps.matching.services import compatibilidad, puntuar
from apps.usuarios.aplicacion.contratos import actor_autenticado


@login_required
@require_http_methods(["GET"])
def detalle_convocatoria(request, pk):
    try:
        ficha = detalle(actor_autenticado(request.user.pk), pk)
    except NoEncontrada as error:
        raise Http404("Convocatoria inexistente") from error
    registrar_vista(request.user.pk, pk)
    _, motivos = puntuar(request.user, ficha)
    match, chips = compatibilidad(request.user, ficha)
    return render(request, "convocatorias/detalle.html", {
        "conv": ficha, "carreras_objetivo": carreras_de_ficha(ficha),
        "motivos": motivos, "match": match, "chips": chips,
        "guardada": pk in ids_guardados(request.user.pk),
    })
