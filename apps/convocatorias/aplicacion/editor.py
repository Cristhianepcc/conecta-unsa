"""Comandos de edición y envío de convocatorias (C10)."""
from dataclasses import dataclass

from django.core.exceptions import ValidationError
from django.db import transaction

from apps.core.aplicacion.configuracion import pesos_transparencia
from apps.empresas.aplicacion.contratos import empresa_de_reclutador, empresa_para_publicacion
from apps.taxonomia.aplicacion.catalogo import carreras_por_ids

from apps.convocatorias import flujo
from apps.convocatorias.aplicacion.consultas import NoEncontrada, proyectar
from apps.convocatorias.aplicacion.destino import tipo_destino
from apps.convocatorias.dominio.estados import ESTADO_CADUCADA, ESTADO_RECHAZADA, MODALIDADES
from apps.convocatorias.dominio.transparencia import calcular_transparencia, desglose_transparencia
from apps.convocatorias.models import CREADA_POR_EMPRESA, Convocatoria
from apps.convocatorias.services import errores_legales, faltantes_nivel_1, puntos_por_criterio, validar_legal


CAMPOS_EDITABLES = (
    "tipo", "titulo", "descripcion", "modalidad", "ubicacion", "duracion_estimada",
    "fecha_limite", "medio_postulacion", "email_contacto", "no_discriminacion",
    "subvencion_remuneracion", "jornada_horas", "requiere_convenio", "ciclo_minimo",
    "tiempo_egreso_meses", "regimen", "bases_url", "cronograma", "entidad_otorgante",
    "no_vinculo", "incluye_seguro", "banda_salarial_min", "banda_salarial_max",
    "salario_confidencial", "vacantes", "beneficios", "discapacidad",
)


@dataclass(frozen=True)
class Envio:
    id: int
    estado: str
    destino: str
    transparencia: int
    errores: tuple[str, ...]


def _empresa(actor):
    if actor is None or actor.rol != "reclutador":
        raise PermissionError("Se requiere rol de reclutador")
    return empresa_de_reclutador(actor.usuario_id)


def _convocatoria(empresa_id, convocatoria_id, bloquear=False):
    consulta = Convocatoria.objects.select_for_update() if bloquear else Convocatoria.objects.all()
    conv = consulta.filter(empresa_id=empresa_id, pk=convocatoria_id).first()
    if conv is None:
        raise NoEncontrada(convocatoria_id)
    return conv


def contexto_editor(actor, convocatoria_id=None):
    empresa_id = _empresa(actor)
    empresa = empresa_para_publicacion(empresa_id)
    if convocatoria_id is None:
        if not empresa or not empresa.activa:
            raise PermissionError("La empresa todavía no puede publicar")
        ficha = None
    else:
        ficha, = proyectar([_convocatoria(empresa_id, convocatoria_id)])
    return {"empresa": empresa, "conv": ficha, "puntos_transp": puntos_por_criterio()}


def evaluar_borrador(actor, campos, convocatoria_id=None):
    empresa_id = _empresa(actor)
    conv = (
        Convocatoria(empresa_id=empresa_id, creada_por=CREADA_POR_EMPRESA)
        if convocatoria_id is None else _convocatoria(empresa_id, convocatoria_id)
    )
    empresa = empresa_para_publicacion(empresa_id)
    if not empresa or not empresa.activa:
        raise PermissionError("La empresa todavía no puede publicar")
    if conv.estado in (ESTADO_CADUCADA, ESTADO_RECHAZADA):
        raise EstadoTerminal
    for campo, valor in campos.items():
        setattr(conv, campo, valor)
    pesos = pesos_transparencia()
    conv.transparencia_pct = calcular_transparencia(conv, pesos)
    faltantes = faltantes_nivel_1(conv)
    if not (conv.es_voluntariado or conv.salario_confidencial or
            (conv.banda_salarial_min and conv.banda_salarial_max)):
        faltantes.append("banda_salarial")
    return {
        "transparencia_pct": conv.transparencia_pct,
        "etiqueta_transparencia": conv.etiqueta_transparencia,
        "desglose_transparencia": desglose_transparencia(conv, pesos),
        "faltantes": faltantes,
    }


def _aplicar(conv, campos, carreras_objetivo, *, validar_antes=False):
    desconocidos = campos.keys() - set(CAMPOS_EDITABLES)
    if desconocidos:
        raise ValidationError({campo: "El campo no es editable" for campo in desconocidos})
    ids = tuple(dict.fromkeys(carreras_objetivo)) if carreras_objetivo is not None else None
    if ids is not None:
        carreras = carreras_por_ids(ids)
        if len(carreras) != len(ids) or (validar_antes and any(not carrera.activa for carrera in carreras.values())):
            raise ValidationError({"carreras_objetivo": "Selecciona carreras activas del catálogo."})
    for campo, valor in campos.items():
        setattr(conv, campo, valor)
    conv.full_clean()
    if validar_antes:
        errores = {
            campo: ["Completa este campo para publicar."] for campo in faltantes_nivel_1(conv)
        }
        errores.update(errores_legales(conv))
        if conv.medio_postulacion and tipo_destino(conv.medio_postulacion) is None:
            errores["medio_postulacion"] = ["Usa una URL HTTP(S) o un correo válido."]
        if errores:
            raise ValidationError(errores)
        conv.save()
        if ids is not None:
            conv.reemplazar_carreras_objetivo(ids)
        flujo.procesar_envio(conv)
        ficha, = proyectar([conv])
        return ficha
    # El flujo HTML guarda los campos válidos del formulario aun cuando falta la validación de negocio.
    conv.save()
    conv.reemplazar_carreras_objetivo(ids)
    errores = []
    if faltantes_nivel_1(conv):
        errores.append("Faltan campos fundamentales o la declaración de no discriminación.")
    errores.extend(validar_legal(conv))
    destino = "" if errores else flujo.procesar_envio(conv)
    return Envio(conv.pk, conv.estado, destino, conv.transparencia_pct, tuple(errores))


@transaction.atomic
def enviar(actor, campos, carreras_objetivo=()):
    contexto = contexto_editor(actor)
    conv = Convocatoria(empresa_id=contexto["empresa"].id, creada_por=CREADA_POR_EMPRESA)
    return _aplicar(conv, campos, carreras_objetivo)


@transaction.atomic
def corregir_y_reenviar(actor, convocatoria_id, campos, carreras_objetivo=()):
    conv = _convocatoria(_empresa(actor), convocatoria_id, bloquear=True)
    return _aplicar(conv, campos, carreras_objetivo)

class EstadoTerminal(ValueError):
    pass


@transaction.atomic
def publicar_rest(actor, campos, carreras_objetivo=()):
    contexto = contexto_editor(actor)
    convocatoria = Convocatoria(empresa_id=contexto["empresa"].id, creada_por=CREADA_POR_EMPRESA)
    return _aplicar(convocatoria, campos, carreras_objetivo, validar_antes=True)


@transaction.atomic
def corregir_rest(actor, identificador, campos, carreras_objetivo=None):
    empresa_id = _empresa(actor)
    convocatoria = _convocatoria(empresa_id, identificador, bloquear=True)
    empresa = empresa_para_publicacion(empresa_id)
    if not empresa or not empresa.activa:
        raise PermissionError("La empresa todavía no puede publicar")
    if convocatoria.estado in (ESTADO_CADUCADA, ESTADO_RECHAZADA):
        raise EstadoTerminal
    return _aplicar(convocatoria, campos, carreras_objetivo, validar_antes=True)
