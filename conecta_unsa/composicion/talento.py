"""Combina los contratos de Matching y Convocatorias para las pantallas de talento."""
from django.shortcuts import render

from apps.convocatorias.aplicacion.consultas import guardadas as consultar_guardadas
from apps.convocatorias.aplicacion.consultas import historial as consultar_historial
from apps.convocatorias.aplicacion.consultas import ids_guardados
from apps.matching.aplicacion.recomendaciones import evaluar_varias, feed
from apps.taxonomia.aplicacion.catalogo import carreras_por_ids
from apps.usuarios.decorators import egresado_required
from apps.usuarios.services import asegurar_perfil_talento, completitud_perfil


def _items(recomendaciones):
    return [
        {"conv": item.convocatoria, "match": item.match, "chips": item.chips}
        for item in recomendaciones
    ]


@egresado_required
def dashboard(request):
    uid = request.user.pk
    talento = asegurar_perfil_talento(request.user)
    tipo = request.GET.get("tipo") or ""
    orden = request.GET.get("orden") or "afinidad"
    recomendado = feed(uid, filtro_tipo=tipo, orden=orden)
    guardadas_ids = ids_guardados(uid)
    return render(request, "usuarios/dashboard.html", {
        "items": _items(recomendado.items), "talento": talento, "total": recomendado.total,
        "carrera": carreras_por_ids([talento.carrera_id]).get(talento.carrera_id),
        "tipo": tipo, "orden": orden, "tipos_presentes": recomendado.tipos_presentes,
        "completitud": completitud_perfil(talento), "guardadas_ids": guardadas_ids,
        "n_guardadas": len(guardadas_ids), "resumen_n": recomendado.resumen_n,
    })


@egresado_required
def guardadas(request):
    uid = request.user.pk
    return render(request, "usuarios/guardadas.html", {
        "items": _items(evaluar_varias(uid, consultar_guardadas(uid))),
        "guardadas_ids": ids_guardados(uid),
    })


@egresado_required
def historial(request):
    uid = request.user.pk
    return render(request, "usuarios/historial.html", {
        "items": _items(evaluar_varias(uid, consultar_historial(uid))),
        "guardadas_ids": ids_guardados(uid),
    })
