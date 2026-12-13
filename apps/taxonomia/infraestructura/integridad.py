"""Protege referencias antes de que el colector de Django limpie relaciones M2M."""
from django.db import connections
from django.db.models import ProtectedError
from django.db.models.signals import pre_delete
from django.dispatch import receiver

from apps.taxonomia.models import Carrera


CONSULTAS_REFERENCIAS = (
    "SELECT 1 FROM usuarios_perfiltalento WHERE carrera_id = %s",
    "SELECT 1 FROM usuarios_perfiltalento_carreras_extra WHERE carrera_id = %s",
    "SELECT 1 FROM convocatorias_convocatoria_carreras_objetivo WHERE carrera_id = %s",
    "SELECT 1 FROM taxonomia_grupoafin_carreras WHERE carrera_id = %s",
)


def carreras_referenciadas(ids, *, using="default"):
    ids = tuple(ids)
    if not ids:
        return set()

    referencias = set()
    with connections[using].cursor() as cursor:
        for identificador in ids:
            for consulta in CONSULTAS_REFERENCIAS:
                cursor.execute(consulta, (identificador,))
                if cursor.fetchone():
                    referencias.add(identificador)
                    break
    return referencias


@receiver(pre_delete, sender=Carrera, dispatch_uid="proteger_carrera_referenciada")
def proteger_carrera(sender, instance, using, **kwargs):
    sender.objects.using(using).select_for_update().get(pk=instance.pk)
    if carreras_referenciadas([instance.pk], using=using):
        raise ProtectedError("La carrera tiene referencias activas en el catálogo o perfiles.", [instance])
