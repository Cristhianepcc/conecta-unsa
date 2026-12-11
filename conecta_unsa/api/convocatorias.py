"""Adaptadores CON-01–09."""

from django.http import Http404
from django.utils.timezone import localdate
from rest_framework import serializers

from apps.convocatorias.aplicacion import consultas, editor
from apps.convocatorias.aplicacion.destino import mailto, tipo_destino
from apps.core.constants import TIPOS_CONVOCATORIA
from apps.matching.aplicacion.recomendaciones import evaluar, evaluar_varias

from .base import Booleano, Entrada, Entero, ErrorAPI, Texto, VistaAPI, datos, validar
from .representaciones import afinidad, convocatoria_detalle, convocatoria_gestion, resumen_convocatoria


class EscrituraConvocatoria(Entrada):
    tipo = serializers.ChoiceField(TIPOS_CONVOCATORIA)
    titulo = Texto(max_length=255)
    descripcion = Texto()
    modalidad = serializers.ChoiceField(editor.MODALIDADES)
    ubicacion = Texto(max_length=160)
    duracion_estimada = Texto(max_length=120)
    fecha_limite = serializers.DateField()
    medio_postulacion = Texto(max_length=255)
    email_contacto = serializers.EmailField()
    no_discriminacion = Booleano()
    subvencion_remuneracion = serializers.DecimalField(10, 2, min_value=0, allow_null=True, required=False)
    jornada_horas = Entero(min_value=0, max_value=2147483647, allow_null=True, required=False)
    requiere_convenio = Booleano(allow_null=True, required=False)
    ciclo_minimo = Entero(min_value=0, max_value=2147483647, allow_null=True, required=False)
    tiempo_egreso_meses = Entero(min_value=0, max_value=2147483647, allow_null=True, required=False)
    regimen = Texto(max_length=120, allow_blank=True, required=False)
    bases_url = serializers.URLField(allow_blank=True, required=False)
    cronograma = Texto(allow_blank=True, required=False)
    entidad_otorgante = Texto(max_length=160, allow_blank=True, required=False)
    no_vinculo = Booleano(required=False)
    incluye_seguro = Booleano(allow_null=True, required=False)
    banda_salarial_min = serializers.DecimalField(10, 2, min_value=0, allow_null=True, required=False)
    banda_salarial_max = serializers.DecimalField(10, 2, min_value=0, allow_null=True, required=False)
    salario_confidencial = Booleano(required=False)
    vacantes = Entero(min_value=0, max_value=2147483647, allow_null=True, required=False)
    beneficios = Texto(allow_blank=True, required=False)
    discapacidad = Booleano(required=False)
    carreras_objetivo = serializers.ListField(child=Entero(min_value=1), required=False)


class EstadoGuardado(Entrada):
    guardada = Booleano()


class BorradorTransparencia(Entrada):
    convocatoria_id = Entero(min_value=1, required=False)
    tipo = serializers.ChoiceField(TIPOS_CONVOCATORIA, allow_blank=True, required=False)
    titulo = Texto(max_length=255, allow_blank=True, required=False)
    descripcion = Texto(allow_blank=True, required=False)
    duracion_estimada = Texto(max_length=120, allow_blank=True, required=False)
    modalidad = serializers.ChoiceField(editor.MODALIDADES, allow_blank=True, required=False)
    ubicacion = Texto(max_length=160, allow_blank=True, required=False)
    fecha_limite = serializers.DateField(allow_null=True, required=False)
    no_discriminacion = Booleano(required=False)
    vacantes = Entero(min_value=0, max_value=2147483647, allow_null=True, required=False)
    banda_salarial_min = serializers.DecimalField(10, 2, min_value=0, allow_null=True, required=False)
    banda_salarial_max = serializers.DecimalField(10, 2, min_value=0, allow_null=True, required=False)
    salario_confidencial = Booleano(required=False)
    beneficios = Texto(allow_blank=True, required=False)
    medio_postulacion = Texto(max_length=255, allow_blank=True, required=False)
    email_contacto = Texto(max_length=254, allow_blank=True, required=False)
    discapacidad = Booleano(required=False)


class EdicionConvocatoria(VistaAPI):
    roles = ("reclutador",)

    def get(self, request, id):
        try:
            contexto = editor.contexto_editor(request.actor, id)
        except consultas.NoEncontrada as error:
            raise Http404 from error
        return datos(convocatoria_gestion(contexto["conv"]))


class TransparenciaBorrador(VistaAPI):
    roles = ("reclutador",)

    def post(self, request):
        campos = validar(BorradorTransparencia, request.data)
        identificador = campos.pop("convocatoria_id", None)
        try:
            return datos(editor.evaluar_borrador(request.actor, campos, identificador))
        except consultas.NoEncontrada as error:
            raise Http404 from error
        except PermissionError as error:
            raise ErrorAPI(403, "prohibido", str(error)) from error
        except editor.EstadoTerminal as error:
            raise ErrorAPI(409, "conflicto", "La convocatoria no se puede reenviar en su estado actual.") from error


class NuevaConvocatoria(VistaAPI):
    roles = ("reclutador",)

    def post(self, request):
        campos = validar(EscrituraConvocatoria, request.data)
        ids = campos.pop("carreras_objetivo", ())
        try:
            resultado = editor.publicar_rest(request.actor, campos, ids)
        except PermissionError as error:
            raise ErrorAPI(403, "prohibido", str(error)) from error
        return datos(convocatoria_gestion(resultado), 201)


class Convocatoria(VistaAPI):
    def get(self, request, id):
        actor = request.actor
        try:
            ficha = consultas.detalle_visible(actor, id)
        except consultas.NoEncontrada as error:
            raise Http404 from error
        consultas.registrar_vista(actor.usuario_id, id)
        return datos(convocatoria_detalle(ficha, evaluar(actor.usuario_id, ficha),
                                          id in consultas.ids_guardados(actor.usuario_id)))

    def patch(self, request, id):
        if request.actor.rol != "reclutador":
            raise ErrorAPI(403, "prohibido", "Se requiere un reclutador vinculado a la empresa.")
        campos = validar(EscrituraConvocatoria, request.data, partial=True)
        ids = campos.pop("carreras_objetivo", None)
        try:
            ficha = editor.corregir_rest(request.actor, id, campos, ids)
        except consultas.NoEncontrada as error:
            raise Http404 from error
        except PermissionError as error:
            raise ErrorAPI(403, "prohibido", str(error)) from error
        except editor.EstadoTerminal as error:
            raise ErrorAPI(409, "conflicto", "La convocatoria no se puede reenviar en su estado actual.") from error
        return datos(convocatoria_gestion(ficha))


class Postulacion(VistaAPI):
    def post(self, request, id):
        validar(Entrada, request.data)
        try:
            destino, ficha = consultas.medio_postulacion(request.actor, id, localdate())
        except consultas.NoEncontrada as error:
            raise Http404 from error
        tipo = tipo_destino(destino)
        if tipo is None:
            raise ErrorAPI(409, "conflicto", "La convocatoria venció o su medio de postulación no es válido.")
        if tipo == "correo":
            destino = mailto(destino, ficha.titulo, ficha.empresa)
        return datos({"destino": destino})


class Guardado(VistaAPI):
    roles = ("egresado",)

    def put(self, request, id):
        estado = validar(EstadoGuardado, request.data)["guardada"]
        try:
            guardada = consultas.fijar_guardado(request.actor, id, estado)
        except consultas.NoEncontrada as error:
            raise Http404 from error
        return datos({"convocatoria_id": id, "guardada": guardada})


class Guardadas(VistaAPI):
    roles = ("egresado",)

    def get(self, request):
        usuario_id = request.actor.usuario_id
        fichas = consultas.referencias_visibles(consultas.guardadas(usuario_id))
        return datos([
            {**resumen_convocatoria(item.convocatoria), **afinidad(item, True)}
            for item in evaluar_varias(usuario_id, fichas)
        ])


class Historial(VistaAPI):
    roles = ("egresado",)

    def get(self, request):
        usuario_id = request.actor.usuario_id
        fichas = consultas.referencias_visibles(consultas.historial(usuario_id))
        guardadas = consultas.ids_guardados(usuario_id)
        return datos([
            {**resumen_convocatoria(item.convocatoria), **afinidad(item, item.convocatoria.id in guardadas)}
            for item in evaluar_varias(usuario_id, fichas)
        ])
