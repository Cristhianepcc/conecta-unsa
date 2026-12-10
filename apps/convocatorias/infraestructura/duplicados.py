from django.contrib.postgres.search import TrigramSimilarity
from django.db.models.functions import Lower

from apps.convocatorias.models import Convocatoria


def buscar_duplicados(conv, umbral, desde):
    titulo = conv.titulo.lower()
    qs = (
        Convocatoria.objects.filter(empresa_id=conv.empresa_id, creada_en__gte=desde)
        .exclude(pk=conv.pk)
        .annotate(sim=TrigramSimilarity(Lower("titulo"), titulo))
        .filter(sim__gt=umbral)
        .order_by("-sim")
    )
    return [(o, float(o.sim)) for o in qs]
