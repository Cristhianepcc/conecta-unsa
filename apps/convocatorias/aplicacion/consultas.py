"""Contratos de lectura C09, C11 y C12."""
from collections import Counter
from dataclasses import dataclass
from datetime import timedelta

from django.db.models import Avg
from django.utils import timezone

from apps.core.aplicacion.configuracion import pesos_transparencia
from apps.core.constants import TIPOS_CONVOCATORIA
from apps.empresas.aplicacion.contratos import EmpresaFicha, empresa_de_reclutador, fichas_empresa
from apps.taxonomia.aplicacion.catalogo import carreras_por_ids

from apps.convocatorias.dominio.estados import ESTADOS, MODALIDADES, ESTADO_CADUCADA, ESTADO_PUBLICADA
from apps.convocatorias.infraestructura.consultas import vigentes_en
from apps.convocatorias.interacciones import guardadas_de, historial_de
from apps.convocatorias.models import (
    Convocatoria, CarreraObjetivo, InteraccionConvocatoria, INTERACCION_VISTA, INTERACCION_GUARDADA,
)
from apps.convocatorias.dominio.transparencia import desglose_transparencia


class NoEncontrada(LookupError):
    pass


@dataclass(frozen=True)
class FichaConvocatoria:
    datos: dict
    empresa: EmpresaFicha
    carreras_ids: frozenset[int]

    def __getattr__(self, nombre):
        datos = object.__getattribute__(self, "datos")
        try:
            return datos[nombre]
        except KeyError as error:
            raise AttributeError(nombre) from error

    @property
    def pk(self):
        return self.id

    def get_tipo_display(self):
        return dict(TIPOS_CONVOCATORIA).get(self.tipo, self.tipo)

    def get_estado_display(self):
        return dict(ESTADOS).get(self.estado, self.estado)

    def get_modalidad_display(self):
        return dict(MODALIDADES).get(self.modalidad, self.modalidad)


def proyectar(filas):
    filas = list(filas)
    empresas = fichas_empresa({conv.empresa_id for conv in filas})
    carreras = {}
    for conv_id, carrera_id in CarreraObjetivo.objects.filter(
        convocatoria_id__in=[conv.pk for conv in filas]
    ).values_list("convocatoria_id", "carrera_id"):
        carreras.setdefault(conv_id, set()).add(carrera_id)
    return tuple(
        FichaConvocatoria(
            {
                **{campo.attname: getattr(conv, campo.attname) for campo in Convocatoria._meta.concrete_fields},
                "etiqueta_transparencia": conv.etiqueta_transparencia,
                "dias_para_cierre": conv.dias_para_cierre,
                "cierra_pronto": conv.cierra_pronto,
                "activa": conv.activa,
                "medio_efectivo": conv.medio_efectivo,
                "medio_es_correo": conv.medio_es_correo,
            },
            empresas[conv.empresa_id], frozenset(carreras.get(conv.pk, ())),
        ) for conv in filas
    )


def candidatas_vigentes(fecha_local, tipos=None, carreras_ids=None):
    consulta = vigentes_en(fecha_local)
    if tipos is not None:
        consulta = consulta.filter(tipo__in=tipos)
    if carreras_ids is not None:
        consulta = consulta.filter(vinculos_carrera__carrera_id__in=carreras_ids).distinct()
    return proyectar(consulta)


def candidata_por_id(convocatoria_id):
    return next(iter(proyectar(Convocatoria.objects.filter(pk=convocatoria_id))), None)


def detalle(actor, convocatoria_id):
    if actor is None:
        raise PermissionError("Se requiere un actor autenticado")
    ficha = candidata_por_id(convocatoria_id)
    if ficha is None:
        raise NoEncontrada(convocatoria_id)
    return ficha


def detalle_visible(actor, convocatoria_id):
    ficha = detalle(actor, convocatoria_id)
    if ficha.estado == ESTADO_PUBLICADA or actor.rol == "admin":
        return ficha
    if actor.rol == "reclutador" and empresa_de_reclutador(actor.usuario_id) == ficha.empresa_id:
        return ficha
    if ficha.estado == ESTADO_CADUCADA and actor.rol == "egresado" and InteraccionConvocatoria.objects.filter(
        convocatoria_id=convocatoria_id, usuario_id=actor.usuario_id,
        tipo__in=(INTERACCION_VISTA, INTERACCION_GUARDADA),
    ).exists():
        return ficha
    raise NoEncontrada(convocatoria_id)


def fijar_guardado(actor, convocatoria_id, guardada):
    if not guardada:
        guardadas_propias = InteraccionConvocatoria.objects.filter(
            usuario_id=actor.usuario_id, convocatoria_id=convocatoria_id, tipo=INTERACCION_GUARDADA,
        )
        eliminadas, _ = guardadas_propias.delete()
        if eliminadas:
            return False
    ficha = detalle_visible(actor, convocatoria_id)
    if guardada and ficha.estado != ESTADO_PUBLICADA:
        raise NoEncontrada(convocatoria_id)
    if guardada:
        InteraccionConvocatoria.objects.get_or_create(
            usuario_id=actor.usuario_id, convocatoria_id=convocatoria_id, tipo=INTERACCION_GUARDADA,
        )
    return guardada


def referencias_visibles(fichas):
    return tuple(ficha for ficha in fichas if ficha.estado in (ESTADO_PUBLICADA, ESTADO_CADUCADA))


def carreras_de_ficha(ficha):
    return tuple(carrera.nombre for carrera in carreras_por_ids(ficha.carreras_ids).values())


def registrar_vista(usuario_id, convocatoria_id):
    InteraccionConvocatoria.objects.update_or_create(
        usuario_id=usuario_id, convocatoria_id=convocatoria_id, tipo=INTERACCION_VISTA,
    )


def alternar_guardado(usuario_id, convocatoria_id):
    guardada, creada = InteraccionConvocatoria.objects.get_or_create(
        usuario_id=usuario_id, convocatoria_id=convocatoria_id, tipo=INTERACCION_GUARDADA,
    )
    if not creada:
        guardada.delete()
    return creada


def ids_guardados(usuario_id):
    return set(InteraccionConvocatoria.objects.filter(
        usuario_id=usuario_id, tipo=INTERACCION_GUARDADA
    ).values_list("convocatoria_id", flat=True))


def guardadas(usuario_id):
    return proyectar(guardadas_de(usuario_id))


def historial(usuario_id):
    return proyectar(historial_de(usuario_id))


def medio_postulacion(actor, convocatoria_id, fecha_local):
    ficha = detalle(actor, convocatoria_id)
    if ficha.estado != ESTADO_PUBLICADA:
        raise NoEncontrada(convocatoria_id)
    registrar_vista(actor.usuario_id, convocatoria_id)
    if ficha.fecha_limite and ficha.fecha_limite < fecha_local:
        return "", ficha
    return ficha.medio_efectivo, ficha


def datos_portada(fecha_local, inicio_semana, limite=6):
    vigentes = vigentes_en(fecha_local)
    nuevas = vigentes.filter(creada_en__gte=inicio_semana)
    vistas = InteraccionConvocatoria.objects.filter(tipo=INTERACCION_VISTA)
    pares = CarreraObjetivo.objects.filter(convocatoria__in=vigentes).values_list("convocatoria_id", "carrera_id")
    nuevos = tuple(nuevas.values_list("id", flat=True))
    return {
        "vigentes": vigentes.count(),
        "destacadas": proyectar(vigentes.order_by("-transparencia_pct", "-creada_en")[:limite]),
        "nuevas": nuevos,
        "empresas_nuevas": nuevas.values("empresa_id").distinct().count(),
        "vistas": vistas.count(),
        "vistas_nuevas": vistas.filter(creado_en__gte=inicio_semana).count(),
        "empresas_participantes": vigentes.values("empresa_id").distinct().count(),
        "indice_transparencia": round(vigentes.aggregate(p=Avg("transparencia_pct"))["p"] or 0),
        "pares_convocatoria_carrera": tuple(pares),
    }


def datos_panel_empresa(empresa_id, fecha_local):
    convocatorias = list(Convocatoria.objects.filter(empresa_id=empresa_id))
    ids_activas = tuple(
        conv.pk for conv in convocatorias if conv.estado == ESTADO_PUBLICADA and
        (conv.fecha_limite is None or conv.fecha_limite >= fecha_local)
    )
    interacciones = InteraccionConvocatoria.objects.filter(convocatoria__empresa_id=empresa_id)
    semana = fecha_local - timedelta(days=7)
    semana_previa = fecha_local - timedelta(days=14)

    def resumen(tipo):
        datos = interacciones.filter(tipo=tipo)
        anterior = datos.filter(creado_en__date__gte=semana_previa, creado_en__date__lt=semana).count()
        actual = datos.filter(creado_en__date__gte=semana).count()
        return {"total": datos.count(), "delta": round((actual - anterior) / anterior * 100) if anterior else None}

    pesos = pesos_transparencia() if convocatorias else ()
    return {
        "convocatorias": proyectar(convocatorias), "activas": ids_activas,
        "conteos": dict(Counter(conv.estado for conv in convocatorias)),
        "desglose_transparencia": {conv.pk: desglose_transparencia(conv, pesos) for conv in convocatorias},
        "interacciones": {"vistas": resumen(INTERACCION_VISTA), "guardadas": resumen(INTERACCION_GUARDADA)},
    }
