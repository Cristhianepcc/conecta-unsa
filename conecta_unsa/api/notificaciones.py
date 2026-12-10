"""Lectura y marcado de C15 mediante NOT-01–02."""

from dataclasses import asdict

from rest_framework import serializers

from apps.notificaciones.aplicacion.avisos import buzon, marcar_leidas, no_leidas

from .base import Entrada, Entero, VistaAPI, datos, validar


class Canal(Entrada):
    canal = serializers.ChoiceField(choices=("todas", "institucionales"), default="todas")


class EstadoLectura(Entrada):
    ids = serializers.ListField(child=Entero(min_value=1), required=False)


class Buzon(VistaAPI):
    def get(self, request):
        canal_rest = validar(Canal, request.query_params)["canal"]
        canal = "institucional" if canal_rest == "institucionales" else "todos"
        usuario_id = request.actor.usuario_id
        avisos = buzon(usuario_id, canal, 50)
        return datos({"items": [asdict(aviso) for aviso in avisos.items], "sin_leer": no_leidas(usuario_id, canal)})


class Lectura(VistaAPI):
    def patch(self, request):
        ids = validar(EstadoLectura, request.data).get("ids")
        usuario_id = request.actor.usuario_id
        actualizadas = marcar_leidas(usuario_id, ids=ids)
        return datos({"actualizadas": actualizadas, "sin_leer": no_leidas(usuario_id)})
