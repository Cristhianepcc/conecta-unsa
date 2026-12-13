"""Traduce la FK física de convocatorias a la protección de borrado de Django."""
from django.db import connections
from django.db.models import ProtectedError
from django.db.models.signals import pre_delete
from django.dispatch import receiver

from apps.empresas.models import Empresa


def empresas_referenciadas(ids, using):
    ids = tuple(ids)
    if not ids:
        return set()

    referencias = set()
    with connections[using].cursor() as cursor:
        for identificador in ids:
            cursor.execute(
                "SELECT 1 FROM convocatorias_convocatoria WHERE empresa_id = %s",
                (identificador,),
            )
            if cursor.fetchone():
                referencias.add(identificador)
    return referencias


@receiver(pre_delete, sender=Empresa, dispatch_uid="proteger_empresa_referenciada")
def proteger_empresa(sender, instance, using, **kwargs):
    sender.objects.using(using).select_for_update().get(pk=instance.pk)
    if empresas_referenciadas([instance.pk], using):
        raise ProtectedError("La empresa tiene convocatorias asociadas.", [instance])
