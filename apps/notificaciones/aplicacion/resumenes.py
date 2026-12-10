"""Resumen semanal y deduplicación a partir del historial propio."""

from django.db import transaction
from django.urls import reverse

from apps.matching.aplicacion.recomendaciones import feed
from apps.usuarios.aplicacion.contratos import (
    Destinatario, destinatario_con_talento, destinatarios_con_talento,
)

from apps.notificaciones.aplicacion.avisos import notificar
from apps.notificaciones.infraestructura.correo import enviar_resumen
from apps.notificaciones.models import ConvocatoriaEnviada, ResumenSemanalLog, TIPO_NUEVA_PERTINENTE


def construir_resumen(usuario_id: int) -> list:
    enviadas = set(ConvocatoriaEnviada.objects.filter(
        resumen__usuario_id=usuario_id,
    ).values_list("convocatoria_id", flat=True).order_by().distinct())
    return [item.convocatoria for item in feed(usuario_id).items if item.convocatoria.id not in enviadas]


@transaction.atomic
def _registrar_envio(usuario_id: int, convocatorias) -> None:
    resumen = ResumenSemanalLog.objects.create(usuario_id=usuario_id)
    ConvocatoriaEnviada.objects.bulk_create([
        ConvocatoriaEnviada(resumen=resumen, convocatoria_id=convocatoria.id)
        for convocatoria in convocatorias
    ])
    notificar(
        usuario_id, f"Tu resumen semanal tiene {len(convocatorias)} oportunidad(es).",
        tipo=TIPO_NUEVA_PERTINENTE, url=reverse("usuarios:dashboard"),
    )


def _enviar(destinatario: Destinatario | None) -> bool:
    if destinatario is None or destinatario.frecuencia == "ninguna" or not destinatario.correo:
        return False
    convocatorias = construir_resumen(destinatario.usuario_id)
    if not convocatorias:
        return False
    enviar_resumen(destinatario, convocatorias)
    _registrar_envio(destinatario.usuario_id, convocatorias)
    return True


def enviar_resumen_a(usuario_id: int) -> bool:
    return _enviar(destinatario_con_talento(usuario_id))


def enviar_resumenes() -> int:
    return sum(_enviar(destinatario) for destinatario in destinatarios_con_talento("resumen"))
