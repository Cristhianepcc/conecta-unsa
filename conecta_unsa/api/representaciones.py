"""Proyecciones REST que comparten las pantallas de oportunidades."""


from decimal import Decimal

from apps.convocatorias.aplicacion.editor import CAMPOS_EDITABLES


def resumen_convocatoria(conv):
    return {
        "id": conv.id, "titulo": conv.titulo, "tipo": conv.tipo,
        "empresa": {"id": conv.empresa.id, "nombre": str(conv.empresa), "verificada": conv.empresa.verificada},
        "estado": conv.estado, "modalidad": conv.modalidad, "ubicacion": conv.ubicacion,
        "fecha_limite": conv.fecha_limite, "transparencia_pct": conv.transparencia_pct,
        "etiqueta_transparencia": conv.etiqueta_transparencia,
    }

def convocatoria_gestion(conv):
    ficha = resumen_convocatoria(conv)
    for campo in CAMPOS_EDITABLES:
        valor = getattr(conv, campo)
        ficha[campo] = str(valor) if isinstance(valor, Decimal) else valor
    ficha["carreras_objetivo"] = sorted(conv.carreras_ids)
    ficha.update(
        creada_por=conv.creada_por, comentario_revision=conv.comentario_revision,
        fecha_publicacion=conv.fecha_publicacion,
    )
    return ficha


def convocatoria_detalle(conv, evaluacion, guardada):
    ficha = convocatoria_gestion(conv)
    for campo in ("creada_por", "comentario_revision", "fecha_publicacion", "email_contacto", "medio_postulacion"):
        ficha.pop(campo)
    if ficha["salario_confidencial"]:
        ficha.pop("banda_salarial_min")
        ficha.pop("banda_salarial_max")
    ficha.update(activa=conv.activa, guardada=guardada, match=evaluacion.match,
                 motivos=evaluacion.motivos, chips=evaluacion.chips)
    return ficha
