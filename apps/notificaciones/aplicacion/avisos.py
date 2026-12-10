"""Entrada de Notificaciones para la observación de una convocatoria (C15)."""

from apps.notificaciones.models import Notificacion, TIPO_OBSERVADA


def crear_aviso_observacion(usuario_id: int, convocatoria_id: int, titulo: str, comentario: str) -> int:
    return Notificacion.objects.create(
        usuario_id=usuario_id,
        tipo=TIPO_OBSERVADA,
        mensaje=f"Tu convocatoria «{titulo}» fue observada: {comentario}",
    ).pk
