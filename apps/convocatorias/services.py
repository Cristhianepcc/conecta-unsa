"""Aplicación de las políticas de Convocatorias con la configuración vigente."""
from apps.core.aplicacion.configuracion import parametros_convocatoria, pesos_transparencia

from .dominio import reglas, transparencia
from .dominio.reglas import campos_requeridos, faltantes_nivel_1
from .models import Convocatoria


def validar_legal(conv: Convocatoria) -> list[str]:
    return reglas.validar_legal(conv, parametros_convocatoria())


def errores_legales(conv: Convocatoria) -> dict[str, list[str]]:
    return reglas.errores_legales(conv, parametros_convocatoria())


def calcular_transparencia(conv: Convocatoria) -> int:
    return transparencia.calcular_transparencia(conv, pesos_transparencia())


def desglose_transparencia(conv: Convocatoria) -> list[dict]:
    return transparencia.desglose_transparencia(conv, pesos_transparencia())
