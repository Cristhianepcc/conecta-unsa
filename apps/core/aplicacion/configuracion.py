"""Contratos de lectura de configuración operativa (C01–C03)."""

from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from apps.core.constants import CRITERIOS_TRANSPARENCIA
from apps.core.models import AdminAllowlist, ParametroLegal, PesoTransparencia, ReglaElegibilidad


@dataclass(frozen=True)
class ParametrosConvocatoria:
    rmv: Decimal
    tope_jornada_practica_preprofesional: int
    tope_jornada_practica_profesional: int
    umbral_similitud_duplicado: Decimal
    limite_difusion_30d: int


@dataclass(frozen=True)
class PonderacionTransparencia:
    criterio: str
    etiqueta: str
    peso: int


def tipos_habilitados(estado_academico: str) -> set[str]:
    return set(ReglaElegibilidad.objects.filter(
        estado_academico=estado_academico, permitido=True
    ).values_list("tipo_convocatoria", flat=True))


def estados_habilitados(tipo: str) -> set[str]:
    return estados_habilitados_por_tipo((tipo,)).get(tipo, set())


def estados_habilitados_por_tipo(tipos) -> dict[str, set[str]]:
    estados = defaultdict(set)
    reglas = ReglaElegibilidad.objects.filter(
        tipo_convocatoria__in=tipos, permitido=True,
    ).values_list("tipo_convocatoria", "estado_academico")
    for tipo, estado in reglas:
        estados[tipo].add(estado)
    return dict(estados)


def _valor(parametros, clave, defecto):
    try:
        return type(defecto)(parametros[clave])
    except (KeyError, ValueError, InvalidOperation):
        return defecto


def parametros_convocatoria() -> ParametrosConvocatoria:
    defaults = {
        "rmv": Decimal("0"),
        "tope_jornada_practica_preprofesional": 0,
        "tope_jornada_practica_profesional": 0,
        "umbral_similitud_duplicado": Decimal("0.6"),
        "limite_difusion_30d": 5,
    }
    valores = dict(ParametroLegal.objects.filter(clave__in=defaults).values_list("clave", "valor"))
    return ParametrosConvocatoria(**{
        clave: _valor(valores, clave, defecto) for clave, defecto in defaults.items()
    })


def pesos_transparencia() -> tuple[PonderacionTransparencia, ...]:
    filas = tuple(PesoTransparencia.objects.values_list("criterio", "etiqueta", "peso"))
    return tuple(PonderacionTransparencia(*fila) for fila in filas or CRITERIOS_TRANSPARENCIA)


def admin_autorizado(correo: str) -> bool:
    return bool(correo) and AdminAllowlist.objects.filter(email__iexact=correo).exists()
