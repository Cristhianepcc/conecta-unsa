from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .aplicacion.avisos import buzon, marcar_leidas


@login_required
@require_http_methods(["GET"])
def lista(request):
    """Centro de notificaciones (campana). Al abrirlo se marcan como leídas."""
    bandeja = buzon(request.user.pk, "todos", 50)
    marcar_leidas(request.user.pk)
    return render(
        request,
        "notificaciones/lista.html",
        {"notificaciones": bandeja.items, "sin_leer": bandeja.sin_leer},
    )


@login_required
@require_http_methods(["GET"])
def institucionales(request):
    """Bandeja de mensajes institucionales (comunicados oficiales de la UNSA).

    Canal dedicado, separado de las notificaciones operativas de la campana.
    """
    bandeja = buzon(request.user.pk, "institucional", 50)
    marcar_leidas(request.user.pk, ids=[aviso.id for aviso in bandeja.items if not aviso.leido])
    return render(
        request,
        "notificaciones/institucionales.html",
        {"mensajes": bandeja.items, "sin_leer": bandeja.sin_leer},
    )


@login_required
@require_http_methods(["POST"])
def marcar_todas_leidas(request):
    marcar_leidas(request.user.pk)
    return redirect("notificaciones:lista")
