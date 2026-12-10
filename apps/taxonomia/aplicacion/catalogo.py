"""Proyecciones de Taxonomía para consumidores del catálogo (C04)."""
from dataclasses import dataclass

from apps.taxonomia.models import Area, Carrera, Facultad, GrupoAfin
from apps.taxonomia.services import expandir as expandir_modelos


@dataclass(frozen=True)
class CarreraDatos:
    id: int
    nombre: str
    facultad_id: int
    area_id: int
    activa: bool


def _carreras(query):
    return tuple(
        CarreraDatos(*fila) for fila in
        query.values_list("id", "nombre", "facultad_id", "facultad__area_id", "activa")
    )


def carreras_por_ids(ids):
    return {carrera.id: carrera for carrera in _carreras(Carrera.objects.filter(pk__in=ids))}


def carreras_catalogadas():
    return _carreras(Carrera.objects.all())


def carreras_activas():
    return _carreras(Carrera.objects.filter(activa=True))


def carrera_activa_por_nombre(nombre):
    return next(iter(_carreras(Carrera.objects.filter(nombre=nombre, activa=True)[:1])), None)


def catalogo():
    grupos = GrupoAfin.objects.prefetch_related("carreras")
    return {
        "areas": tuple(Area.objects.values("id", "nombre", "orden")),
        "facultades": tuple(Facultad.objects.values("id", "nombre", "area_id")),
        "carreras": carreras_activas(),
        "grupos_afines": tuple({
            "id": grupo.pk, "nombre": grupo.nombre,
            "carrera_ids": tuple(carrera.pk for carrera in grupo.carreras.all() if carrera.activa),
        } for grupo in grupos),
    }


def expandir(selecciones):
    modelos = {"area": Area, "facultad": Facultad, "carrera": Carrera, "grupo_afin": GrupoAfin}
    entradas = []
    for tipo, id_seleccion in selecciones:
        try:
            entradas.append(modelos[tipo].objects.get(pk=id_seleccion))
        except (KeyError, Area.DoesNotExist, Facultad.DoesNotExist,
                Carrera.DoesNotExist, GrupoAfin.DoesNotExist) as error:
            raise ValueError(f"Selección académica desconocida: {tipo}({id_seleccion})") from error
    return {carrera.pk for carrera in expandir_modelos(entradas)}
