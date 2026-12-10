"""Expone el contador y las últimas notificaciones a las plantillas (campana)."""

from .aplicacion.avisos import buzon, no_leidas


def notificaciones(request):
    if not request.user.is_authenticated:
        return {
            "notificaciones_no_leidas": 0,
            "notificaciones_recientes": [],
            "mensajes_no_leidos": 0,
        }
    return {
        "notificaciones_no_leidas": no_leidas(request.user.pk),
        "notificaciones_recientes": buzon(request.user.pk, "todos", 5).items,
        "mensajes_no_leidos": no_leidas(request.user.pk, "institucional"),
    }
