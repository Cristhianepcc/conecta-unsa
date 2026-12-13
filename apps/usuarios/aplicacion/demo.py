"""Identidades sintéticas habilitadas únicamente en el entorno de desarrollo."""

from django.conf import settings
from django.contrib.auth import authenticate

from .contratos import actor_rest


CUENTAS_DEMO = {
    "egresado": ("demo_egresado", "demo.egresado@unsa.edu.pe"),
    "admin": ("demo_admin", "demo.admin@unsa.edu.pe"),
}


def demo_habilitada():
    return settings.DEBUG and settings.DEMO_MODE and settings.FRONTEND_DEMO_LOGIN


def cuenta_demo(request, rol, password):
    username, correo = CUENTAS_DEMO[rol]
    usuario = authenticate(request, username=username, password=password)
    if usuario is None or usuario.email.casefold() != correo or usuario.is_staff or usuario.is_superuser:
        return None, None
    actor = actor_rest(usuario.pk)
    if actor is None or actor.rol != rol:
        return None, None
    return usuario, actor


def identidad_demo(usuario):
    return (usuario.get_username(), usuario.email.casefold()) in CUENTAS_DEMO.values()
