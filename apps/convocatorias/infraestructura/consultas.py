from django.db.models import Q

from apps.convocatorias.models import Convocatoria, ESTADO_PUBLICADA


def vigentes_en(fecha):
    return Convocatoria.objects.filter(estado=ESTADO_PUBLICADA).filter(
        Q(fecha_limite__gte=fecha) | Q(fecha_limite__isnull=True)
    )
