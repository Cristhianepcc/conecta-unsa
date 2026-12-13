"""Compone métricas y proyecciones del panel empresarial."""
from dataclasses import dataclass

from django.utils.timezone import localdate

from apps.convocatorias.aplicacion.consultas import FichaConvocatoria, datos_panel_empresa
from apps.matching.aplicacion.recomendaciones import alcances


@dataclass
class FilaPanel:
    ficha: FichaConvocatoria
    desglose_transparencia: list


def _metricas(datos):
    activas = set(datos["activas"])
    fichas = datos["convocatorias"]
    return {
        "activas": len(activas), "publicadas": datos["conteos"].get("publicada", 0),
        "total": len(fichas), "alcance": sum(alcances(c for c in fichas if c.id in activas).values()),
        **datos["interacciones"],
    }


def contexto_dashboard(empresa):
    contexto = {"empresa": empresa}
    if empresa is None:
        return contexto
    if empresa.activa:
        datos = datos_panel_empresa(empresa.id, localdate())
        conteos = {"todas": len(datos["convocatorias"]), **datos["conteos"]}
        suma = 0
        agregado, filas = {}, []
        for ficha in datos["convocatorias"]:
            criterios = datos["desglose_transparencia"][ficha.id]
            filas.append(FilaPanel(ficha, criterios))
            suma += ficha.transparencia_pct
            for item in criterios:
                criterio = agregado.setdefault(item["criterio"], {
                    "etiqueta": item["etiqueta"], "puntos": item["puntos"], "cumplen": 0,
                })
                criterio["cumplen"] += item["presente"]
        contexto.update(
            metricas=_metricas(datos), convocatorias=filas, conteos=conteos,
            atencion=_resumen_atencion(datos["convocatorias"]),
            transparencia_resumen=_resumen_transparencia(filas, suma, agregado),
        )
    return contexto


def _resumen_atencion(convs):
    observadas = [conv for conv in convs if conv.estado == "observada"]
    por_vencer = [
        conv
        for conv in convs
        if conv.estado == "publicada"
        and conv.dias_para_cierre is not None
        and 0 <= conv.dias_para_cierre <= 7
    ]
    return {
        "observadas": len(observadas),
        "obs_unica": observadas[0] if len(observadas) == 1 else None,
        "por_vencer": len(por_vencer),
    }


def _resumen_transparencia(convs, suma_pct, agg):
    if not convs:
        return None
    total = len(convs)
    criterios = sorted(
        agg.values(),
        key=lambda item: (item["cumplen"] / total, -item["puntos"]),
    )
    for item in criterios:
        item["total"] = total
        item["falta"] = total - item["cumplen"]
    return {
        "promedio": round(suma_pct / total),
        "total": total,
        "criterios": criterios[:4],
    }
