"""Políticas puras de elegibilidad, afinidad y compatibilidad."""
from apps.core import constants


# Relevancia: tipo de credencial → tipos de convocatoria que potencia (matching.md Layer 3).
RELEVANCIA_CREDENCIAL = {
    "idioma": {constants.TIPO_EMPLEO, constants.TIPO_TRAINEE, constants.TIPO_CONSULTORIA},
    "articulo": {constants.TIPO_BECA},
    "tesis": {constants.TIPO_BECA},
    "representacion": {constants.TIPO_TRAINEE},
    "incubadora_jaku": {constants.TIPO_CONSULTORIA, constants.TIPO_TRAINEE},
    "intercambio": {constants.TIPO_EMPLEO, constants.TIPO_TRAINEE},
    "olimpiada": {constants.TIPO_BECA, constants.TIPO_TRAINEE},
    "voluntariado": {constants.TIPO_VOLUNTARIADO},
    "practica_convalidada": {constants.TIPO_EMPLEO, constants.TIPO_PRACTICA_PROFESIONAL},
}

PESO_CREDENCIAL = 10
PESO_CREDENCIAL_VERIFICADA = 15  # mayor confianza (matching.md: verificado > autodeclarado)
PESO_TIPO_PREFERIDO = 12

# Etiqueta corta de cada credencial para los chips de "por qué te recomendamos".
CHIP_CREDENCIAL = {
    "idioma": "Idioma",
    "representacion": "Liderazgo",
    "tesis": "Investigación",
    "articulo": "Investigación",
    "practica_convalidada": "Experiencia previa",
    "incubadora_jaku": "Innovación",
    "intercambio": "Internacional",
    "olimpiada": "Excelencia",
    "voluntariado": "Voluntariado",
}


def compatibilidad(perfil, conv):
    """% de compatibilidad (0-100) + chips de motivos cortos para la tarjeta de oportunidad.

    Base por haber pasado los gates (elegibilidad + carrera); bonus por carrera propia,
    credenciales afines y tipo preferido. Explicable (sin IA).
    """
    pct = 55
    chips: list[str] = []
    if not perfil:
        return pct, chips

    if perfil.carrera_id and perfil.carrera_id in conv.carreras_ids:
        pct += 15
        chips.append(perfil.carrera_nombre)
    elif perfil.carrera_id:
        pct += 6  # llega por carrera afín de interés

    for cred in perfil.credenciales:
        if conv.tipo in RELEVANCIA_CREDENCIAL.get(cred.tipo, set()):
            pct += 8 if cred.fuente == "verificado" else 6
            chip = CHIP_CREDENCIAL.get(cred.tipo, cred.tipo_nombre)
            if chip not in chips:
                chips.append(chip)

    if conv.tipo in (perfil.tipos_preferidos or []):
        pct += 8
        chips.append("Tipo preferido")

    return min(pct, 100), chips


def puntuar(perfil, conv):
    """Devuelve (puntaje, motivos) explicables para una convocatoria (CA-3/CA-4)."""
    puntaje = 0
    motivos: list[str] = []
    if not perfil:
        return puntaje, motivos

    for cred in perfil.credenciales:
        tipos_potenciados = RELEVANCIA_CREDENCIAL.get(cred.tipo, set())
        if conv.tipo in tipos_potenciados:
            peso = PESO_CREDENCIAL_VERIFICADA if cred.fuente == "verificado" else PESO_CREDENCIAL
            puntaje += peso
            # Motivo conciso: solo la credencial (sin repetir "coincide con tu credencial").
            motivos.append(cred.detalle or cred.tipo_nombre)

    if conv.tipo in (perfil.tipos_preferidos or []):
        puntaje += PESO_TIPO_PREFERIDO
        motivos.append("tipo que prefieres")

    return puntaje, motivos


def carreras_elegibles(perfil):
    if perfil is None or perfil.carrera_id is None:
        return None
    return perfil.carreras_extra_ids | {perfil.carrera_id}


def ordenar_por_afinidad(items):
    return sorted(items, key=lambda item: (
        -item.puntaje, -item.convocatoria.transparencia_pct, -item.convocatoria.id,
    ))
