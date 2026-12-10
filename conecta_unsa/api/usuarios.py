"""Adaptadores de perfil, preferencias y credenciales REST."""

from django.core.exceptions import ObjectDoesNotExist
from django.http import Http404
from rest_framework import serializers
from rest_framework.response import Response

from apps.usuarios.aplicacion import perfil_rest as servicio

from .base import Booleano, Entrada, Entero, ErrorAPI, Texto, VistaAPI, VistaPublica, datos, validar


class AltaPerfil(Entrada):
    dni = Texto(required=False, max_length=8, allow_blank=True)
    carrera_id = Entero(required=False, min_value=1)
    estado_academico = serializers.ChoiceField(servicio.ESTADOS_ACADEMICOS, required=False)
    consentimiento_datos = Booleano()
    consentimiento_matching = Booleano()
    consentimiento_credencial_publica = Booleano(required=False)


class Preferencias(Entrada):
    carrera_id = Entero(required=False, min_value=1)
    estado_academico = serializers.ChoiceField(servicio.ESTADOS_ACADEMICOS, required=False)
    carreras_extra = serializers.ListField(child=Entero(min_value=1), required=False)
    frecuencia = serializers.ChoiceField(servicio.FRECUENCIAS, required=False)
    tipos_preferidos = serializers.ListField(
        child=serializers.ChoiceField(servicio.TIPOS_CONVOCATORIA), required=False,
    )
    categorias_silenciadas = serializers.ListField(
        child=serializers.ChoiceField(servicio.TIPOS_CONVOCATORIA), required=False,
    )


class AltaCredencial(Entrada):
    tipo = serializers.ChoiceField(servicio.CREDENCIAL_TIPOS)
    detalle = Texto(required=False, allow_blank=True, max_length=255)
    visible_para_empresas = Booleano(required=False)


class Visibilidad(Entrada):
    activa = Booleano()


class Egresado(VistaAPI):
    roles = ("egresado",)


class Perfil(Egresado):
    def get(self, request):
        return datos(servicio.perfil_propio(request.actor.usuario_id))

    def put(self, request):
        campos = validar(AltaPerfil, request.data)
        try:
            return datos(servicio.completar_perfil(request.actor.usuario_id, **campos))
        except servicio.PerfilCompleto as error:
            raise ErrorAPI(409, "conflicto", "El perfil ya está completo.") from error


class PreferenciasPropias(Egresado):
    def patch(self, request):
        return datos(servicio.editar_preferencias(request.actor.usuario_id, validar(Preferencias, request.data)))


class Credenciales(Egresado):
    def post(self, request):
        return datos(servicio.agregar_credencial(request.actor.usuario_id, validar(AltaCredencial, request.data)), 201)


class Credencial(Egresado):
    def delete(self, request, id):
        try:
            servicio.eliminar_credencial(request.actor.usuario_id, id)
        except ObjectDoesNotExist as error:
            raise Http404 from error
        return Response(status=204)


class CredencialPublicaPropia(Egresado):
    def put(self, request):
        campos = validar(Visibilidad, request.data)
        return datos(servicio.cambiar_visibilidad(request.actor.usuario_id, **campos))


class CredencialPublica(VistaPublica):
    def get(self, request, slug):
        try:
            credencial = servicio.credencial_por_slug(slug)
        except ObjectDoesNotExist as error:
            raise Http404 from error
        return datos(credencial, headers={"X-Robots-Tag": "noindex, nofollow"})
