"""Adaptadores EMP-01–04 y multipart del perfil empresarial."""

import json

from django.core.exceptions import ObjectDoesNotExist
from django.http import Http404
from rest_framework import serializers
from rest_framework.parsers import JSONParser, MultiPartParser

from apps.empresas.aplicacion.contratos import empresa_de_reclutador, empresa_para_publicacion
from apps.empresas.presentacion import perfil_rest
from conecta_unsa.composicion.empresa import contexto_dashboard

from .base import Entrada, VistaAPI, VistaPublica, datos, validar
from .representaciones import resumen_convocatoria


class Registro(Entrada):
    empresa = serializers.DictField()
    reclutador = serializers.DictField()


class Archivos(Entrada):
    logo_img = serializers.ImageField(required=False)
    banner_img = serializers.ImageField(required=False)


def _partes(request, claves):
    if request.content_type.split(";", 1)[0] != "multipart/form-data":
        return request.data, {}
    internos = {*claves, *perfil_rest.IMAGENES}
    errores = {k: ["La parte no se admite."] for k in request.data.keys() - internos}
    if errores:
        raise serializers.ValidationError(errores)
    datos_json = {}
    for campo in claves:
        if campo not in request.data:
            continue
        try:
            valor = json.loads(request.data.get(campo))
        except (ValueError, TypeError) as error:
            raise serializers.ValidationError({campo: ["Se requiere una parte JSON válida."]}) from error
        if not isinstance(valor, dict):
            raise serializers.ValidationError({campo: ["Se requiere un objeto JSON."]})
        datos_json[campo] = valor
    subida = {campo: request.data[campo] for campo in perfil_rest.IMAGENES if campo in request.data}
    return datos_json, validar(Archivos, subida)


def _empresa_id(request):
    identificador = empresa_de_reclutador(request.actor.usuario_id)
    if identificador is None:
        raise Http404
    return identificador


class NuevaEmpresa(VistaPublica):
    parser_classes = (JSONParser, MultiPartParser)

    def post(self, request):
        cuerpo, archivos = _partes(request, ("empresa", "reclutador"))
        entrada = validar(Registro, cuerpo)
        return datos(perfil_rest.registrar(entrada["empresa"], entrada["reclutador"], archivos), 201)


class EmpresaPropia(VistaAPI):
    parser_classes = (JSONParser, MultiPartParser)
    roles = ("reclutador",)

    def get(self, request):
        try:
            return datos(perfil_rest.perfil_empresa(_empresa_id(request)))
        except ObjectDoesNotExist as error:
            raise Http404 from error

    def patch(self, request):
        identificador = _empresa_id(request)
        cuerpo, archivos = _partes(request, ("empresa",))
        if request.content_type.split(";", 1)[0] == "multipart/form-data":
            cuerpo = cuerpo.get("empresa", {})
        if not isinstance(cuerpo, dict):
            raise serializers.ValidationError({"empresa": ["Se requiere un objeto JSON."]})
        try:
            return datos(perfil_rest.editar(identificador, cuerpo, archivos))
        except ObjectDoesNotExist as error:
            raise Http404 from error


class DashboardEmpresa(VistaAPI):
    roles = ("reclutador",)

    def get(self, request):
        identificador = _empresa_id(request)
        ficha = empresa_para_publicacion(identificador)
        if ficha is None:
            raise Http404
        contexto = contexto_dashboard(ficha)
        atencion = contexto.get("atencion")
        if atencion is not None:
            observada = atencion["obs_unica"]
            atencion = {
                "observadas": atencion["observadas"], "por_vencer": atencion["por_vencer"],
                "obs_unica_id": observada.id if observada else None,
            }
        return datos({
            "empresa": perfil_rest.perfil_empresa(identificador), "completitud": ficha.completitud,
            "metricas": contexto.get("metricas"), "conteos": contexto.get("conteos", {}),
            "convocatorias": [
                {**resumen_convocatoria(fila.ficha), "comentario_revision": fila.ficha.comentario_revision,
                 "desglose_transparencia": fila.desglose_transparencia}
                for fila in contexto.get("convocatorias", ())
            ],
            "atencion": atencion, "transparencia_resumen": contexto.get("transparencia_resumen"),
        })
