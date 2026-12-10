"""Decisiones y consultas administrativas del contexto Convocatorias (C13)."""
from django.db import transaction
from django.db.models import Avg, Q
from django.utils import timezone

from apps.empresas.aplicacion.contratos import buscar_empresa_ids

from apps.convocatorias import flujo
from apps.convocatorias.aplicacion.consultas import NoEncontrada, carreras_de_ficha, proyectar
from apps.convocatorias.dominio.moderacion import TransicionInvalida
from apps.convocatorias.models import Convocatoria, ESTADO_OBSERVADA, ESTADO_PENDIENTE, ESTADO_PUBLICADA
from apps.convocatorias.services import faltantes_nivel_1


def _exigir_admin(actor):
    if actor is None or actor.rol != "admin":
        raise PermissionError("Se requiere rol administrativo")


def _obtener(convocatoria_id, bloquear=False):
    queryset = Convocatoria.objects.select_for_update() if bloquear else Convocatoria.objects.all()
    conv = queryset.filter(pk=convocatoria_id).first()
    if conv is None:
        raise NoEncontrada(convocatoria_id)
    return conv


def bandeja(actor, q="", filtro="todas", orden="antiguedad"):
    _exigir_admin(actor)
    por_revisar = (
        Convocatoria.objects.filter(estado__in=[ESTADO_PENDIENTE, ESTADO_OBSERVADA])
        .order_by("creada_en")  # FIFO: lo más antiguo (más urgente) primero
    )
    if q:
        por_revisar = por_revisar.filter(
            Q(titulo__icontains=q)
            | Q(empresa_id__in=buscar_empresa_ids(q))
        )

    ahora = timezone.now()
    bandeja, con_duplicado = [], 0
    for conv in por_revisar:
        alertas = flujo.calcular_alertas(conv)
        duplicados = flujo.detectar_duplicado(conv)
        if duplicados:
            con_duplicado += 1
        riesgo = _nivel_riesgo(duplicados, alertas)
        bandeja.append(
            {
                "conv": conv,
                "alertas": alertas,
                "duplicados": [(c.pk, similitud) for c, similitud in duplicados],
                "riesgo": riesgo,
                "dias": (ahora - conv.creada_en).days,
            }
        )

    # Conteos para los chips de filtro (sobre el resultado de búsqueda, sin filtrar)
    conteos = {
        "todas": len(bandeja),
        "pendiente": sum(1 for it in bandeja if it["conv"].estado == ESTADO_PENDIENTE),
        "observada": sum(1 for it in bandeja if it["conv"].estado == ESTADO_OBSERVADA),
        "duplicado": sum(1 for it in bandeja if it["duplicados"]),
        "limpias": sum(1 for it in bandeja if not it["alertas"]),
    }

    predicados = {
        "pendiente": lambda it: it["conv"].estado == ESTADO_PENDIENTE,
        "observada": lambda it: it["conv"].estado == ESTADO_OBSERVADA,
        "duplicado": lambda it: bool(it["duplicados"]),
        "limpias": lambda it: not it["alertas"],
    }
    if filtro in predicados:
        bandeja = [it for it in bandeja if predicados[filtro](it)]

    if orden == "riesgo":
        rango = {"alto": 2, "medio": 1, "ok": 0}
        bandeja.sort(key=lambda it: (-rango[it["riesgo"]], it["conv"].creada_en))

    publicadas = Convocatoria.objects.filter(estado=ESTADO_PUBLICADA)
    metricas = {
        "recibidas": Convocatoria.objects.exclude(estado="borrador").count(),
        "pendientes": Convocatoria.objects.filter(estado=ESTADO_PENDIENTE).count(),
        "validadas": publicadas.count(),
        "duplicados": con_duplicado,
        "indice_transparencia": round(
            publicadas.aggregate(p=Avg("transparencia_pct"))["p"] or 0
        ),
    }
    fichas = proyectar([item["conv"] for item in bandeja])
    for item, ficha in zip(bandeja, fichas):
        item["conv"] = ficha
    return {"bandeja": bandeja, "metricas": metricas, "conteos": conteos, "filtro": filtro, "q": q, "orden": orden}


def _nivel_riesgo(duplicados, alertas):
    if duplicados:
        return "alto"
    if alertas:
        return "medio"
    return "ok"


def revision(actor, convocatoria_id):
    _exigir_admin(actor)
    conv = _obtener(convocatoria_id)
    ficha, = proyectar([conv])
    duplicadas = flujo.detectar_duplicado(conv)
    fichas = proyectar([duplicada for duplicada, _ in duplicadas])
    etiquetas = {f.name: f.verbose_name for f in Convocatoria._meta.get_fields() if hasattr(f, "verbose_name")}
    return {
        "conv": ficha, "alertas": flujo.calcular_alertas(conv),
        "duplicados": [(ficha_dup, similitud) for ficha_dup, (_, similitud) in zip(fichas, duplicadas)],
        "faltantes": [etiquetas.get(campo, campo) for campo in faltantes_nivel_1(conv)],
        "carreras_objetivo": carreras_de_ficha(ficha),
    }


@transaction.atomic
def decidir_revision(actor, convocatoria_id, accion, comentario=""):
    _exigir_admin(actor)
    conv = _obtener(convocatoria_id, bloquear=True)
    comentario = comentario.strip()
    if accion == "aprobar":
        flujo.aprobar(conv)
    elif accion == "observar":
        if not comentario:
            raise ValueError("Debes escribir un comentario para observar.")
        flujo.observar(conv, comentario)
    elif accion == "rechazar":
        flujo.rechazar(conv, comentario)
    else:
        raise ValueError("Acción no válida.")
    observacion = ({
        "convocatoria_id": conv.pk, "empresa_id": conv.empresa_id,
        "titulo": conv.titulo, "comentario": comentario,
    } if accion == "observar" else None)
    return {
        "estado": conv.estado, "comentario": conv.comentario_revision,
        "fecha_publicacion": conv.fecha_publicacion, "observacion": observacion,
    }


def _motivo_omision(conv):
    if conv is None:
        return "no_encontrada"
    if conv.estado != ESTADO_PENDIENTE:
        return "estado_invalido"
    if flujo.calcular_alertas(conv):
        return "con_alertas"
    return None


def _aprobar_lote(actor, ids, *, solo_bandeja=False):
    _exigir_admin(actor)
    solicitadas = sorted(set(ids))
    consulta = Convocatoria.objects.select_for_update().filter(id__in=solicitadas).order_by("id")
    if solo_bandeja:
        consulta = consulta.filter(estado__in=(ESTADO_PENDIENTE, ESTADO_OBSERVADA))
    convocatorias = {conv.pk: conv for conv in consulta}
    aprobadas, omitidas = [], []
    for identificador in convocatorias if solo_bandeja else solicitadas:
        conv = convocatorias.get(identificador)
        motivo = _motivo_omision(conv)
        if motivo:
            omitidas.append({"id": identificador, "motivo": motivo})
        else:
            flujo.aprobar(conv)
            aprobadas.append(identificador)
    return {"aprobadas": aprobadas, "omitidas": omitidas}


@transaction.atomic
def aprobar_lote(actor, ids):
    resultado = _aprobar_lote(actor, ids, solo_bandeja=True)
    return {"aprobados": resultado["aprobadas"], "omitidos": [item["id"] for item in resultado["omitidas"]]}


@transaction.atomic
def aprobar_lote_rest(actor, ids):
    return _aprobar_lote(actor, ids)
