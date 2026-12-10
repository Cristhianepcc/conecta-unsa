"""Adaptador del feed MAT-01."""

from rest_framework import serializers

from apps.convocatorias.aplicacion.consultas import ids_guardados
from apps.core.constants import TIPOS_CONVOCATORIA
from apps.matching.aplicacion.recomendaciones import feed

from .base import Entrada, VistaAPI, datos, validar
from .representaciones import resumen_convocatoria


class FiltrosFeed(Entrada):
    tipo = serializers.ChoiceField(TIPOS_CONVOCATORIA, required=False)
    orden = serializers.ChoiceField(("afinidad", "reciente", "transparencia"), default="afinidad")


class Feed(VistaAPI):
    roles = ("egresado",)

    def get(self, request):
        filtros = validar(FiltrosFeed, request.query_params)
        usuario_id = request.actor.usuario_id
        feed_usuario = feed(usuario_id, filtro_tipo=filtros.get("tipo", ""), orden=filtros["orden"])
        guardadas = ids_guardados(usuario_id)
        return datos({
            "items": [
                {
                    "convocatoria": resumen_convocatoria(item.convocatoria),
                    "match": item.match, "chips": item.chips, "guardada": item.convocatoria.id in guardadas,
                }
                for item in feed_usuario.items
            ],
            "total": feed_usuario.total, "resumen_n": feed_usuario.resumen_n,
            "tipos_presentes": feed_usuario.tipos_presentes, "n_guardadas": len(guardadas),
        })
