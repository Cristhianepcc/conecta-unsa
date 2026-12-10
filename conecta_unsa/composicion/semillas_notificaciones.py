"""Selección de datos de demostración para la semilla de la campana."""

from apps.convocatorias.aplicacion.consultas import proyectar
from apps.convocatorias.dominio.estados import ESTADO_PENDIENTE, ESTADO_PUBLICADA
from apps.convocatorias.models import Convocatoria


def candidatas_demo():
    publicadas = Convocatoria.objects.filter(estado=ESTADO_PUBLICADA)
    primera = publicadas.first()
    seleccion = (
        publicadas.filter(titulo__icontains="Trainee de Datos").first() or primera,
        publicadas.filter(titulo__icontains="Marketing").first() or publicadas.last(),
        publicadas.filter(titulo__icontains="Finanzas").first() or primera,
    )
    fichas = iter(proyectar(convocatoria for convocatoria in seleccion if convocatoria is not None))
    return tuple(next(fichas) if convocatoria is not None else None for convocatoria in seleccion)


def pendientes_demo():
    return Convocatoria.objects.filter(estado=ESTADO_PENDIENTE).count()
