"""Proyecciones REST que comparten las pantallas de oportunidades."""


def resumen_convocatoria(conv):
    return {
        "id": conv.id, "titulo": conv.titulo, "tipo": conv.tipo,
        "empresa": {"id": conv.empresa.id, "nombre": str(conv.empresa), "verificada": conv.empresa.verificada},
        "estado": conv.estado, "modalidad": conv.modalidad, "ubicacion": conv.ubicacion,
        "fecha_limite": conv.fecha_limite, "transparencia_pct": conv.transparencia_pct,
        "etiqueta_transparencia": conv.etiqueta_transparencia,
    }
