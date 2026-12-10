"""Adaptadores TAX-01 e INT-01. La ruta de DNI por sesión se mantiene separada."""

from dataclasses import asdict

from rest_framework import serializers

from apps.integraciones.padron import consultar_dni, dni_valido
from apps.taxonomia.aplicacion.catalogo import catalogo

from .base import Entrada, Texto, VistaAPI, datos, validar


class Catalogo(VistaAPI):
    def get(self, request):
        salida = catalogo()
        return datos({
            **salida,
            "carreras": [
                {"id": carrera.id, "facultad_id": carrera.facultad_id, "nombre": carrera.nombre}
                for carrera in salida["carreras"]
            ],
        })


class EntradaDNI(Entrada):
    dni = Texto(max_length=8)

    def validate_dni(self, valor):
        if not dni_valido(valor):
            raise serializers.ValidationError("El DNI debe tener 8 dígitos.")
        return valor


class ValidarDNI(VistaAPI):
    roles = ("egresado",)

    def get(self, request):
        resultado = consultar_dni(validar(EntradaDNI, request.query_params)["dni"])
        if resultado is None:
            return datos({"estado": "no_encontrado"})
        return datos({"estado": "validado", **asdict(resultado)})
