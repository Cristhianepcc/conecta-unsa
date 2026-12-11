"""Proyecciones REST que comparten las pantallas de oportunidades."""


from decimal import Decimal

from apps.convocatorias.aplicacion.destino import tipo_destino
from apps.convocatorias.aplicacion.editor import CAMPOS_EDITABLES


def resumen_convocatoria(conv):
    ficha = {
        "id": conv.id, "titulo": conv.titulo, "tipo": conv.tipo,
        "empresa": {
            "id": conv.empresa.id, "nombre": str(conv.empresa), "verificada": conv.empresa.verificada,
            "logo_src": conv.empresa.logo_src, "banner_src": conv.empresa.banner_src,
            "es_referencial": conv.empresa.es_referencial,
        },
        "estado": conv.estado, "modalidad": conv.modalidad, "ubicacion": conv.ubicacion,
        "fecha_limite": conv.fecha_limite, "transparencia_pct": conv.transparencia_pct,
        "etiqueta_transparencia": conv.etiqueta_transparencia,
        "creada_en": conv.creada_en, "fecha_publicacion": conv.fecha_publicacion,
        "dias_para_cierre": conv.dias_para_cierre, "cierra_pronto": conv.cierra_pronto,
        "salario_confidencial": conv.salario_confidencial,
    }
    if not conv.salario_confidencial:
        ficha["banda_salarial_min"] = _serializar(conv.banda_salarial_min)
        ficha["banda_salarial_max"] = _serializar(conv.banda_salarial_max)
    return ficha


def _serializar(valor):
    return str(valor) if isinstance(valor, Decimal) else valor


def convocatoria_gestion(conv):
    ficha = resumen_convocatoria(conv)
    for campo in CAMPOS_EDITABLES:
        ficha[campo] = _serializar(getattr(conv, campo))
    ficha["carreras_objetivo"] = sorted(conv.carreras_ids)
    ficha.update(
        creada_por=conv.creada_por, comentario_revision=conv.comentario_revision,
        fecha_publicacion=conv.fecha_publicacion,
    )
    return ficha


def convocatoria_detalle(conv, evaluacion, guardada):
    ficha = convocatoria_gestion(conv)
    for campo in ("creada_por", "comentario_revision", "email_contacto", "medio_postulacion"):
        ficha.pop(campo)
    if ficha["salario_confidencial"]:
        ficha.pop("banda_salarial_min")
        ficha.pop("banda_salarial_max")
    medio = tipo_destino(conv.medio_efectivo) if conv.activa else None
    ficha.update(activa=conv.activa, medio_disponible=medio is not None,
                 medio_es_correo=medio == "correo", **afinidad(evaluacion, guardada))
    return ficha


def afinidad(evaluacion, guardada):
    return {"guardada": guardada, "match": evaluacion.match, "motivos": evaluacion.motivos,
            "chips": evaluacion.chips}
