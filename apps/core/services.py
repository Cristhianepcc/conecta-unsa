"""Composición de portada sobre los contratos C04 y C12."""
from datetime import timedelta
from types import SimpleNamespace

from django.utils import timezone

from apps.convocatorias.aplicacion.consultas import datos_portada
from apps.taxonomia.aplicacion.catalogo import carreras_por_ids, catalogo


CATEGORIAS_PROFESIONALES = [
    ("Ingenierías", "cpu", {"area": "Ingenierías y Ciencias Básicas"}),
    ("Ciencias Económicas", "trending-up",
     {"facultades": ["Administración", "Ciencias Contables, Financieras y Economía"]}),
    ("Ciencias Sociales", "users",
     {"facultades": ["Ciencias Histórico Sociales",
                     "Psicología, Relaciones Industriales y Ciencias de la Comunicación"]}),
    ("Salud", "heart-pulse", {"area": "Biomédicas"}),
    ("Educación", "book-open", {"facultades": ["Educación"]}),
    ("Derecho", "scale", {"facultades": ["Derecho"]}),
    ("Otras áreas", "shapes",
     {"facultades": ["Filosofía y Humanidades", "Arquitectura, Urbanismo y Artes"]}),
]


def _portada(limite=6):
    ahora = timezone.now()
    datos = datos_portada(timezone.localdate(), ahora - timedelta(days=7), limite)
    pares = datos["pares_convocatoria_carrera"]
    carreras = carreras_por_ids({carrera for _, carrera in pares})
    datos_catalogo = catalogo()
    areas = [SimpleNamespace(**fila) for fila in datos_catalogo["areas"]]
    area_nombre = {area.id: area.nombre for area in areas}
    facultad_nombre = {fila["id"]: fila["nombre"] for fila in datos_catalogo["facultades"]}
    por_area, por_facultad = {}, {}
    nuevas = set(datos["nuevas"])
    con_carrera, areas_nuevas = set(), set()
    for conv_id, carrera_id in pares:
        carrera = carreras[carrera_id]
        por_area.setdefault(carrera.area_id, set()).add(conv_id)
        por_facultad.setdefault(carrera.facultad_id, set()).add(conv_id)
        if conv_id in nuevas:
            con_carrera.add(conv_id)
            areas_nuevas.add(carrera.area_id)
    tiles = []
    for label, icono, filtro in CATEGORIAS_PROFESIONALES:
        if "area" in filtro:
            candidatas = [ids for id_area, ids in por_area.items() if area_nombre[id_area] == filtro["area"]]
        else:
            candidatas = [
                ids for id_facultad, ids in por_facultad.items()
                if facultad_nombre[id_facultad] in filtro["facultades"]
            ]
        tiles.append({"label": label, "icono": icono, "conteo": len(set().union(*candidatas))})
    return {
        "metricas": {
            "convocatorias_activas": datos["vigentes"], "carreras_cubiertas": len(carreras),
            "indice_transparencia": datos["indice_transparencia"],
            "empresas_participantes": datos["empresas_participantes"], "vistas": datos["vistas"],
        },
        "categorias": tiles,
        "areas": [{"area": area, "conteo": len(por_area.get(area.id, ()))} for area in areas],
        "destacadas": datos["destacadas"],
        "resumen": {
            "desde": (ahora - timedelta(days=6)).date(), "hasta": ahora.date(),
            "nuevas": len(nuevas), "empresas": datos["empresas_nuevas"],
            "areas": len(areas_nuevas) + bool(nuevas - con_carrera), "vistas": datos["vistas_nuevas"],
        },
    }


def contexto_portada():
    return _portada()


def metricas_landing():
    return _portada()["metricas"]


def categorias_con_conteo():
    return _portada()["areas"]


def categorias_profesionales():
    return _portada()["categorias"]


def convocatorias_destacadas(limite=6):
    return _portada(limite)["destacadas"]


def resumen_semanal_landing():
    return _portada()["resumen"]
