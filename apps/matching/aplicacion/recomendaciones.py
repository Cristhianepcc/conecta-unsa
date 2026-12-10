"""C14: recomendación por ID con lecturas en lote de C01, C06 y C09."""
from collections import Counter
from dataclasses import dataclass

from django.utils import timezone

from apps.convocatorias.aplicacion.consultas import FichaConvocatoria, candidatas_vigentes
from apps.core.aplicacion.configuracion import estados_habilitados, tipos_habilitados
from apps.core.constants import TIPOS_CONVOCATORIA
from apps.usuarios.aplicacion.contratos import contar_talentos, perfil_matching

from apps.matching.dominio import politicas


@dataclass(frozen=True)
class Recomendacion:
    convocatoria: FichaConvocatoria
    puntaje: int
    motivos: tuple[str, ...]
    match: int
    chips: tuple[str, ...]


@dataclass(frozen=True)
class Feed:
    items: tuple[Recomendacion, ...]
    total: int
    resumen_n: int
    tipos_presentes: tuple[dict, ...]


def _evaluar(perfil, candidata):
    puntaje, motivos = politicas.puntuar(perfil, candidata)
    porcentaje, chips = politicas.compatibilidad(perfil, candidata)
    return Recomendacion(candidata, puntaje, tuple(motivos), porcentaje, tuple(chips))


def evaluar_varias(usuario_id, candidatas):
    perfil = perfil_matching(usuario_id)
    return tuple(_evaluar(perfil, candidata) for candidata in candidatas)


def evaluar(usuario_id, candidata):
    return _evaluar(perfil_matching(usuario_id), candidata)


def tipos_elegibles(estado_academico):
    return tipos_habilitados(estado_academico) if estado_academico else set()


def feed(usuario_id, fecha_local=None, filtro_tipo="", orden="afinidad"):
    perfil = perfil_matching(usuario_id)
    tipos = tipos_elegibles(perfil.estado_academico) if perfil and perfil.estado_academico else None
    carreras = politicas.carreras_elegibles(perfil)
    silencio = perfil.categorias_silenciadas if perfil else ()
    candidatas = candidatas_vigentes(fecha_local or timezone.localdate(), tipos=tipos, carreras_ids=carreras)
    ordenadas = politicas.ordenar_por_afinidad([
        _evaluar(perfil, candidata) for candidata in candidatas if candidata.tipo not in silencio
    ])
    conteo = Counter(item.convocatoria.tipo for item in ordenadas)
    etiquetas = dict(TIPOS_CONVOCATORIA)
    presentes = tuple({"value": tipo, "label": etiquetas.get(tipo, tipo), "n": total}
                      for tipo, total in conteo.most_common())
    seleccionadas = [item for item in ordenadas if not filtro_tipo or item.convocatoria.tipo == filtro_tipo]
    if orden == "reciente":
        seleccionadas.sort(key=lambda item: item.convocatoria.creada_en, reverse=True)
    elif orden == "transparencia":
        seleccionadas.sort(key=lambda item: item.convocatoria.transparencia_pct, reverse=True)
    return Feed(tuple(seleccionadas), len(seleccionadas), len(ordenadas), presentes)


def alcance(candidata):
    return contar_talentos(candidata.carreras_ids, estados_habilitados(candidata.tipo))
