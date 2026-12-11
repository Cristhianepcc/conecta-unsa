"""Adaptadores de autenticación e identidad."""

from dataclasses import asdict

from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework.authentication import SessionAuthentication
from rest_framework.response import Response

from apps.empresas.aplicacion.contratos import empresa_de_reclutador
from apps.usuarios.aplicacion.contratos import actor_rest
from apps.usuarios.aplicacion.demo import CUENTAS_DEMO, cuenta_demo, demo_habilitada, identidad_demo
from apps.usuarios.infraestructura.jwt import RefreshInvalido, emitir, renovar, revocar
from apps.usuarios.infraestructura.sesion_institucional import sesion_institucional_verificada

from .base import Entrada, ErrorAPI, Texto, VistaAPI, VistaPublica, datos, validar


class CredencialesEmpresa(Entrada):
    username = Texto(max_length=150)
    password = Texto(trim_whitespace=False, max_length=4096, write_only=True)


class PeticionRefresh(Entrada):
    refresh = Texto(trim_whitespace=False, max_length=4096, write_only=True)


class CredencialesDemo(Entrada):
    rol = serializers.ChoiceField(choices=tuple(CUENTAS_DEMO))
    password = Texto(trim_whitespace=False, max_length=4096, write_only=True)


def cuenta(actor):
    salida = asdict(actor)
    salida["id"] = salida.pop("usuario_id")
    return salida


class Empresa(VistaPublica):
    def post(self, request):
        credenciales = validar(CredencialesEmpresa, request.data)
        usuario = authenticate(request, **credenciales)
        if usuario is None or not usuario.is_active:
            raise ErrorAPI(401, "credenciales_invalidas", "Las credenciales no son válidas.")
        actor = actor_rest(usuario.pk)
        if actor is None or actor.rol != "reclutador" or empresa_de_reclutador(usuario.pk) is None:
            raise ErrorAPI(403, "prohibido", "Se requiere una cuenta vinculada a una empresa.")
        return datos({**emitir(usuario), "cuenta": cuenta(actor)})


class Demo(VistaPublica):
    def post(self, request):
        if not demo_habilitada():
            raise ErrorAPI(404, "no_encontrado", "El recurso no existe.")
        usuario, actor = cuenta_demo(request, **validar(CredencialesDemo, request.data))
        if usuario is None:
            raise ErrorAPI(401, "credenciales_invalidas", "Las credenciales no son válidas.")
        return datos({**emitir(usuario), "cuenta": cuenta(actor)})


class SesionGoogle(SessionAuthentication):
    def authenticate(self, request):
        usuario = request._request.user
        if not sesion_institucional_verificada(request._request, usuario) or identidad_demo(usuario):
            return None
        self.enforce_csrf(request)
        return usuario, None

    def authenticate_header(self, request):
        return "Session"


class Institucional(VistaAPI):
    authentication_classes = (SesionGoogle,)

    def post(self, request):
        validar(Entrada, request.data)
        return datos({**emitir(request.user), "cuenta": cuenta(request.actor)})


class Renovar(VistaPublica):
    def post(self, request):
        token = validar(PeticionRefresh, request.data)["refresh"]
        try:
            return datos(renovar(token))
        except RefreshInvalido as error:
            raise ErrorAPI(401, "refresh_invalido", "El refresh no es válido o ya no está vigente.") from error


class Cerrar(VistaPublica):
    def post(self, request):
        token = validar(PeticionRefresh, request.data)["refresh"]
        try:
            revocar(token)
        except RefreshInvalido as error:
            raise ErrorAPI(401, "refresh_invalido", "El refresh no es válido o ya no está vigente.") from error
        return Response(status=204)


class Identidad(VistaAPI):
    def get(self, request):
        return datos(cuenta(request.actor))
