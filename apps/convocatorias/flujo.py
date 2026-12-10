"""Flujo administrativo de la convocatoria (feature 06; flujo-admin.md).

Máquina de estados, alertas, detección de duplicados (pg_trgm), semáforo de
confianza y caducidad. Todo auditable y sin IA.
"""

from datetime import timedelta

from django.utils import timezone

from apps.core.aplicacion.configuracion import parametros_convocatoria

from .models import (
    ESTADO_BORRADOR,
    ESTADO_CADUCADA,
    ESTADO_OBSERVADA,
    ESTADO_PENDIENTE,
    ESTADO_PUBLICADA,
    ESTADO_RECHAZADA,
    TRANSPARENCIA_ALTA,
    Convocatoria,
)
from .dominio.moderacion import TRANSICIONES, TransicionInvalida, validar_transicion
from .infraestructura.duplicados import buscar_duplicados
from .services import faltantes_nivel_1

# --- Alertas ----------------------------------------------------------------
ALERTA_DUPLICADO = "duplicado"
ALERTA_INCOMPLETA = "incompleta"
ALERTA_BAJA_TRANSPARENCIA = "baja_transparencia"
ALERTA_EXCESO = "exceso_difusion"

# --- Máquina de estados (transiciones válidas) ------------------------------
def mover_estado(conv: Convocatoria, nuevo: str, *, guardar: bool = True) -> Convocatoria:
    """Aplica una transición de estado válida (CA-1) o lanza TransicionInvalida."""
    validar_transicion(conv.estado, nuevo)
    conv.estado = nuevo
    if guardar:
        conv.save(update_fields=["estado"])
    return conv


# --- Detección de duplicados (pg_trgm) --------------------------------------
def detectar_duplicado(conv: Convocatoria):
    """Posibles duplicados: misma empresa + título similar (pg_trgm) + ≤30 días (CA-3).

    Devuelve lista de (convocatoria, similitud) ordenada por similitud desc.
    El admin confirma; el sistema no borra nada.
    """
    umbral = parametros_convocatoria().umbral_similitud_duplicado
    desde = timezone.now() - timedelta(days=30)
    return buscar_duplicados(conv, umbral, desde)


# --- Alertas ----------------------------------------------------------------
def calcular_alertas(conv: Convocatoria) -> set[str]:
    """Calcula las alertas de una convocatoria (CA-2)."""
    alertas: set[str] = set()

    if faltantes_nivel_1(conv):
        alertas.add(ALERTA_INCOMPLETA)

    if conv.transparencia_pct < 50:
        alertas.add(ALERTA_BAJA_TRANSPARENCIA)

    if conv.pk and detectar_duplicado(conv):
        alertas.add(ALERTA_DUPLICADO)

    limite = parametros_convocatoria().limite_difusion_30d
    desde = timezone.now() - timedelta(days=30)
    recientes = (
        Convocatoria.objects.filter(empresa_id=conv.empresa_id, creada_en__gte=desde)
        .exclude(pk=conv.pk)
        .count()
    )
    if recientes >= limite:
        alertas.add(ALERTA_EXCESO)

    return alertas


# --- Semáforo de confianza --------------------------------------------------
def decidir_publicacion(conv: Convocatoria) -> str:
    """'auto' si empresa verificada + sin alertas + alta transparencia 🟢; si no 'revision' (CA-4/CA-5)."""
    if (
        conv.empresa.verificada
        and not calcular_alertas(conv)
        and conv.etiqueta_transparencia == TRANSPARENCIA_ALTA
    ):
        return "auto"
    return "revision"


def procesar_envio(conv: Convocatoria) -> str:
    """Envía la convocatoria: auto-publica o deja en pendiente según el semáforo.

    Asume que ya pasó la validación de `services.publicar`. Devuelve el destino aplicado.
    """
    conv.recalcular_transparencia(guardar=False)
    if decidir_publicacion(conv) == "auto":
        conv.estado = ESTADO_PUBLICADA
        conv.fecha_publicacion = timezone.now()
        conv.save()
        return "auto"
    conv.estado = ESTADO_PENDIENTE
    conv.save()
    return "revision"


# --- Acciones del admin -----------------------------------------------------
def aprobar(conv: Convocatoria) -> Convocatoria:
    mover_estado(conv, ESTADO_PUBLICADA, guardar=False)
    conv.fecha_publicacion = timezone.now()
    conv.save(update_fields=["estado", "fecha_publicacion"])
    return conv


def observar(conv: Convocatoria, comentario: str) -> Convocatoria:
    """Devuelve a la empresa con un comentario (CA-6). La notificación se envía en 08."""
    mover_estado(conv, ESTADO_OBSERVADA, guardar=False)
    conv.comentario_revision = comentario
    conv.save(update_fields=["estado", "comentario_revision"])
    return conv


def rechazar(conv: Convocatoria, comentario: str = "") -> Convocatoria:
    mover_estado(conv, ESTADO_RECHAZADA, guardar=False)
    if comentario:
        conv.comentario_revision = comentario
    conv.save(update_fields=["estado", "comentario_revision"])
    return conv


# --- Caducidad (cron) -------------------------------------------------------
def caducar_vencidas() -> int:
    """Marca como caducadas las convocatorias publicadas cuya fecha límite ya pasó (CA-7)."""
    hoy = timezone.localdate()
    vencidas = Convocatoria.objects.filter(
        estado=ESTADO_PUBLICADA, fecha_limite__lt=hoy
    )
    return vencidas.update(estado=ESTADO_CADUCADA)
