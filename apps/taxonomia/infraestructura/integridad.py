"""Protege referencias antes de que el colector de Django limpie relaciones M2M."""
from django.db import connections
from django.db.models import ProtectedError
from django.db.models.signals import pre_delete
from django.dispatch import receiver

from apps.taxonomia.models import Carrera


# Tablas físicas conservadas por las migraciones de referencias de la Práctica 08.
TABLAS_REFERENTES = (
    "usuarios_perfiltalento",
    "usuarios_perfiltalento_carreras_extra",
    "convocatorias_convocatoria_carreras_objetivo",
    "taxonomia_grupoafin_carreras",
)


def carreras_referenciadas(ids, *, using="default"):
    ids = tuple(ids)
    if not ids:
        return set()
    filtro = ", ".join("%s" for _ in ids)
    consulta = " UNION ".join(
        f"SELECT carrera_id FROM {tabla} WHERE carrera_id IN ({filtro})"
        for tabla in TABLAS_REFERENTES
    )
    with connections[using].cursor() as cursor:
        cursor.execute(consulta, ids * len(TABLAS_REFERENTES))
        return {row[0] for row in cursor.fetchall()}


@receiver(pre_delete, sender=Carrera, dispatch_uid="proteger_carrera_referenciada")
def proteger_carrera(sender, instance, using, **kwargs):
    sender.objects.using(using).select_for_update().get(pk=instance.pk)
    if carreras_referenciadas([instance.pk], using=using):
        raise ProtectedError("La carrera tiene referencias activas en el catálogo o perfiles.", [instance])
