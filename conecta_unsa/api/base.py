"""Presentación compartida de la API REST v1."""

from collections.abc import Mapping

from django.core.exceptions import ValidationError as ValidacionDjango
from django.http import JsonResponse
from django.utils.cache import add_never_cache_headers
from django.views.decorators.http import require_http_methods
from rest_framework import serializers
from rest_framework.exceptions import APIException
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView, exception_handler

from apps.usuarios.aplicacion.contratos import actor_rest


class ErrorAPI(APIException):
    def __init__(self, estado, codigo, mensaje):
        self.status_code = estado
        self.codigo = codigo
        super().__init__(mensaje)


def _campos(errores, ruta=""):
    if isinstance(errores, Mapping):
        return {
            campo: mensajes
            for nombre, detalles in errores.items()
            for campo, mensajes in _campos(detalles, f"{ruta}.{nombre}" if ruta else nombre).items()
        }
    if isinstance(errores, (list, tuple)):
        return {ruta or "non_field_errors": [str(detalle) for detalle in errores]}
    return {ruta or "non_field_errors": [str(errores)]}


_ERRORES_HTTP = {
    400: ("validacion", "Revisa los campos indicados."),
    401: ("no_autenticado", "Se requiere una autenticación vigente."),
    403: ("prohibido", "La cuenta no tiene permiso para esta operación."),
    404: ("no_encontrado", "El recurso no existe."),
    405: ("metodo_no_permitido", "El método no está permitido."),
    406: ("formato_no_aceptable", "El formato solicitado no está disponible."),
    415: ("formato_no_soportado", "El tipo de contenido no está permitido."),
    429: ("limite_solicitudes", "Intenta de nuevo más tarde."),
}


def manejar_error(error, contexto):
    if isinstance(error, ValidacionDjango):
        error = serializers.ValidationError(error.message_dict if hasattr(error, "error_dict") else error.messages)
    respuesta = exception_handler(error, contexto)
    if respuesta is None:
        return None
    if isinstance(error, ErrorAPI):
        codigo, mensaje = error.codigo, str(error.detail)
    else:
        codigo, mensaje = _ERRORES_HTTP.get(
            respuesta.status_code, ("error_api", "No se pudo completar la operación."),
        )
    salida = {"codigo": codigo, "mensaje": mensaje}
    if respuesta.status_code == 400:
        salida["campos"] = _campos(error.detail) if isinstance(error, serializers.ValidationError) else {}
    respuesta.data = {"error": salida}
    return respuesta


class Entrada(serializers.Serializer):
    """Valida campos explícitos, incluidos los que intentan escribir datos calculados."""

    def to_internal_value(self, data):
        if isinstance(data, Mapping):
            desconocidos = data.keys() - self.fields.keys()
            if desconocidos:
                raise serializers.ValidationError({k: ["Este campo no se puede escribir."] for k in desconocidos})
        return super().to_internal_value(data)


class Texto(serializers.CharField):
    def to_internal_value(self, data):
        if not isinstance(data, str):
            self.fail("invalid")
        return super().to_internal_value(data)


class Booleano(serializers.BooleanField):
    def to_internal_value(self, data):
        if type(data) is not bool:
            self.fail("invalid", input=data)
        return data


class Entero(serializers.IntegerField):
    def to_internal_value(self, data):
        if type(data) is not int:
            self.fail("invalid")
        return super().to_internal_value(data)


def validar(serializador, datos, **opciones):
    entrada = serializador(data=datos, **opciones)
    entrada.is_valid(raise_exception=True)
    return entrada.validated_data


def datos(valor, estado=200, **opciones):
    return Response({"data": valor}, status=estado, **opciones)


class ActorPermitido(BasePermission):
    def has_permission(self, request, view):
        request.actor = actor_rest(request.user.pk)
        return request.actor is not None and (not view.roles or request.actor.rol in view.roles)


class VistaAPI(APIView):
    permission_classes = (IsAuthenticated, ActorPermitido)
    roles = ()

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        add_never_cache_headers(response)
        return response


class VistaPublica(VistaAPI):
    authentication_classes = ()
    permission_classes = ()


@require_http_methods(["GET", "HEAD", "OPTIONS", "POST", "PUT", "PATCH", "DELETE"])
def ruta_inexistente(request, **kwargs):
    codigo, mensaje = _ERRORES_HTTP[404]
    respuesta = JsonResponse({"error": {"codigo": codigo, "mensaje": mensaje}}, status=404)
    add_never_cache_headers(respuesta)
    return respuesta
