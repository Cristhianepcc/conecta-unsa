"""Aplicación de las políticas de Convocatorias con la configuración vigente."""
from apps.core.aplicacion.configuracion import parametros_convocatoria, pesos_transparencia

from .dominio import reglas, transparencia
from .dominio.reglas import campos_requeridos, faltantes_nivel_1
from .models import ESTADO_PENDIENTE, Convocatoria


def validar_legal(conv: Convocatoria) -> list[str]:
    return reglas.validar_legal(conv, parametros_convocatoria())


def errores_legales(conv: Convocatoria) -> dict[str, list[str]]:
    return reglas.errores_legales(conv, parametros_convocatoria())


def calcular_transparencia(conv: Convocatoria) -> int:
    return transparencia.calcular_transparencia(conv, pesos_transparencia())


def desglose_transparencia(conv: Convocatoria) -> list[dict]:
    return transparencia.desglose_transparencia(conv, pesos_transparencia())


def faltantes_transparencia(conv: Convocatoria) -> list[dict]:
    """Criterios de transparencia ausentes, mayor impacto primero."""
    return [i for i in desglose_transparencia(conv) if not i["presente"]]


def puntos_por_criterio() -> dict[str, int]:
    """Puntos (%) que aporta cada criterio de transparencia, desde config-as-data.

    Sin convocatoria: alimenta el coaching en vivo del formulario (la barra de
    transparencia que sube mientras la empresa completa campos). Mismas claves que
    CHECKS_TRANSPARENCIA, para que el cálculo del cliente sea fiel al del servidor.
    """
    pesos = pesos_transparencia()
    total = sum(p.peso for p in pesos) or 1
    return {p.criterio: round(p.peso / total * 100) for p in pesos}


def puede_publicar(conv: Convocatoria) -> bool:
    """True si tiene Nivel 1 completo, no_discriminacion y pasa la validación legal."""
    return not faltantes_nivel_1(conv) and not validar_legal(conv)


def publicar(conv: Convocatoria) -> list[str]:
    """Intenta enviar la convocatoria a revisión (estado pendiente).

    Devuelve lista de errores; si está vacía, la convocatoria quedó en `pendiente`.
    """
    errores = []
    faltan = faltantes_nivel_1(conv)
    if faltan:
        if "no_discriminacion" in faltan:
            errores.append("Debes aceptar la declaración de no discriminación (Ley 26772).")
        otros = [f for f in faltan if f != "no_discriminacion"]
        if otros:
            errores.append("Faltan campos fundamentales: " + ", ".join(otros) + ".")
    errores.extend(validar_legal(conv))

    if errores:
        return errores

    conv.recalcular_transparencia(guardar=False)
    conv.estado = ESTADO_PENDIENTE
    conv.save()
    return []
