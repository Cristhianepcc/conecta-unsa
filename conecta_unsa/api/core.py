"""Adaptadores de portada y moderación COR-01–05."""

from django.http import Http404
from rest_framework import serializers

from apps.convocatorias.aplicacion.consultas import NoEncontrada
from apps.convocatorias.aplicacion.moderacion import TransicionInvalida, aprobar_lote_rest, bandeja, revision
from apps.usuarios.aplicacion.demo import demo_habilitada
from conecta_unsa.composicion.moderacion import revisar
from conecta_unsa.composicion.portada import contexto_portada

from .base import Entrada, Entero, ErrorAPI, Texto, VistaAPI, VistaPublica, datos, validar
from .representaciones import convocatoria_gestion, resumen_convocatoria


class FiltrosModeracion(Entrada):
    q = Texto(max_length=255, allow_blank=True, required=False)
    filtro = serializers.ChoiceField(("todas", "pendiente", "observada", "duplicado", "limpias"), default="todas")
    orden = serializers.ChoiceField(("antiguedad", "riesgo"), default="antiguedad")


class AccionModeracion(Entrada):
    accion = serializers.ChoiceField(("aprobar", "observar", "rechazar"))
    comentario = Texto(allow_blank=True, required=False)

    def validate(self, attrs):
        if attrs["accion"] == "observar" and not attrs.get("comentario"):
            raise serializers.ValidationError({"comentario": ["Escribe un comentario para observar."]})
        return attrs


class Lote(Entrada):
    ids = serializers.ListField(child=Entero(min_value=1), allow_empty=False)


class Inicio(VistaPublica):
    def get(self, request):
        contenido = contexto_portada()
        return datos({
            "demo_habilitada": demo_habilitada(),
            "metricas": contenido["metricas"], "categorias": contenido["categorias"],
            "destacadas": [resumen_convocatoria(conv) for conv in contenido["destacadas"]],
            "resumen": contenido["resumen"],
        })


class Admin(VistaAPI):
    roles = ("admin",)


def _duplicados(pares):
    return [{"convocatoria_id": identificador, "similitud": float(similitud)} for identificador, similitud in pares]


class Bandeja(Admin):
    def get(self, request):
        filtros = validar(FiltrosModeracion, request.query_params)
        resultado = bandeja(request.actor, **filtros)
        return datos({
            "bandeja": [
                {"convocatoria": resumen_convocatoria(item["conv"]), "alertas": sorted(item["alertas"]),
                 "duplicados": _duplicados(item["duplicados"]), "riesgo": item["riesgo"], "dias": item["dias"]}
                for item in resultado["bandeja"]
            ],
            "metricas": resultado["metricas"], "conteos": resultado["conteos"],
        })


class Revision(Admin):
    def get(self, request, id):
        try:
            resultado = revision(request.actor, id)
        except NoEncontrada as error:
            raise Http404 from error
        conv = resultado["conv"]
        ficha = convocatoria_gestion(conv)
        empresa = conv.empresa
        ficha["empresa"].update(
            ruc=empresa.ruc, razon_social=empresa.razon_social, estado=empresa.estado,
            estado_nombre=empresa.estado_nombre, web=empresa.web, linkedin=empresa.linkedin,
        )
        return datos({
            "convocatoria": ficha, "alertas": sorted(resultado["alertas"]),
            "duplicados": [
                {"convocatoria_id": candidata.id, "similitud": float(similitud),
                 "convocatoria": resumen_convocatoria(candidata)}
                for candidata, similitud in resultado["duplicados"]
            ],
            "faltantes": resultado["faltantes"],
        })


class Revisar(Admin):
    def post(self, request, id):
        campos = validar(AccionModeracion, request.data)
        try:
            resultado = revisar(request.actor, id, **campos)
        except NoEncontrada as error:
            raise Http404 from error
        except TransicionInvalida as error:
            raise ErrorAPI(409, "conflicto", str(error)) from error
        return datos({
            "id": id, "estado": resultado["estado"], "comentario_revision": resultado["comentario"],
            "fecha_publicacion": resultado["fecha_publicacion"],
        })


class AprobacionLote(Admin):
    def post(self, request):
        return datos(aprobar_lote_rest(request.actor, validar(Lote, request.data)["ids"]))
