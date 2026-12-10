from django.db import transaction

from apps.usuarios.models import CarreraExtra, PerfilTalento


@transaction.atomic
def guardar_preferencias(perfil_id, *, carrera_id, estado_academico, carreras_extra_ids,
                         frecuencia, tipos_preferidos, categorias_silenciadas):
    perfil = PerfilTalento.objects.select_for_update().get(pk=perfil_id)
    perfil.carrera_id = carrera_id
    perfil.estado_academico = estado_academico
    perfil.frecuencia = frecuencia
    perfil.tipos_preferidos = tipos_preferidos
    perfil.categorias_silenciadas = categorias_silenciadas
    perfil.save(update_fields=[
        "carrera_id", "estado_academico", "frecuencia", "tipos_preferidos",
        "categorias_silenciadas", "actualizado_en",
    ])
    ids = set(carreras_extra_ids)
    perfil.carreras_extra.exclude(carrera_id__in=ids).delete()
    existentes = set(perfil.carreras_extra.values_list("carrera_id", flat=True))
    CarreraExtra.objects.bulk_create([
        CarreraExtra(perfil_id=perfil_id, carrera_id=carrera_id)
        for carrera_id in ids - existentes
    ])
