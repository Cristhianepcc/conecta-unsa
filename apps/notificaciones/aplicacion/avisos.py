"""Operaciones públicas para la bandeja y los avisos internos (C15)."""

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from apps.notificaciones.models import Notificacion, TIPO_GENERAL, TIPO_OBSERVADA


@dataclass(frozen=True)
class Aviso:
    id: int
    tipo: str
    mensaje: str
    url: str
    leido: bool
    creado_en: datetime


@dataclass(frozen=True)
class Buzon:
    items: tuple[Aviso, ...]
    sin_leer: int


def notificar(usuario_id: int, mensaje: str, *, tipo=TIPO_GENERAL, url="") -> int:
    return Notificacion.objects.create(
        usuario_id=usuario_id, tipo=tipo, mensaje=mensaje, url=url,
    ).pk


def crear_aviso_observacion(usuario_id: int, convocatoria_id: int, titulo: str, comentario: str) -> int:
    return notificar(
        usuario_id, f"Tu convocatoria «{titulo}» fue observada: {comentario}", tipo=TIPO_OBSERVADA,
    )


def _bandeja(usuario_id: int, canal: Literal["todos", "institucional"]):
    avisos = Notificacion.objects.filter(usuario_id=usuario_id)
    if canal == "institucional":
        return avisos.filter(tipo=TIPO_GENERAL)
    if canal != "todos":
        raise ValueError("Canal de notificación desconocido")
    return avisos


def buzon(usuario_id: int, canal: Literal["todos", "institucional"], limite: int) -> Buzon:
    filas = _bandeja(usuario_id, canal).values_list(
        "id", "tipo", "mensaje", "url", "leido", "creado_en",
    )[:limite]
    items = tuple(Aviso(*fila) for fila in filas)
    return Buzon(items, sum(not aviso.leido for aviso in items))


def marcar_leidas(usuario_id: int, ids=None) -> int:
    avisos = _bandeja(usuario_id, "todos").filter(leido=False)
    if ids is not None:
        avisos = avisos.filter(id__in=ids)
    return avisos.update(leido=True)


def no_leidas(usuario_id: int, canal: Literal["todos", "institucional"] = "todos") -> int:
    return _bandeja(usuario_id, canal).filter(leido=False).count()
