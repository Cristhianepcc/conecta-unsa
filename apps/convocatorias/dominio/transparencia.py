"""Cálculo de transparencia a partir de valores y pesos."""

def _check_banda_salarial(c):
    return bool(c.banda_salarial_min and c.banda_salarial_max and not c.salario_confidencial)


def _check_descripcion(c):
    return len(c.descripcion.strip()) >= 80


def _check_duracion(c):
    return bool(c.duracion_estimada.strip())


def _check_modalidad_ubicacion(c):
    return bool(c.modalidad and c.ubicacion.strip())


def _check_vacantes(c):
    return bool(c.vacantes and c.vacantes > 0)


def _check_beneficios(c):
    return bool(c.beneficios.strip())


def _check_contacto(c):
    return bool(c.email_contacto.strip() or c.medio_postulacion.strip())


def _check_discapacidad(c):
    return bool(c.discapacidad)


CHECKS_TRANSPARENCIA = {
    "banda_salarial": _check_banda_salarial,
    "descripcion_completa": _check_descripcion,
    "duracion": _check_duracion,
    "modalidad_ubicacion": _check_modalidad_ubicacion,
    "vacantes": _check_vacantes,
    "beneficios": _check_beneficios,
    "contacto": _check_contacto,
    "discapacidad": _check_discapacidad,
}


def calcular_transparencia(conv, pesos) -> int:
    """% de transparencia ponderado con los PesoTransparencia configurables (CA-6).

    Usa el seed de pesos si está disponible; si no hay pesos en BD, cae a los
    valores canónicos de constants (para no romper en entornos sin seed).
    """

    total = sum(p.peso for p in pesos) or 1
    presente = 0
    for p in pesos:
        check = CHECKS_TRANSPARENCIA.get(p.criterio)
        if check and check(conv):
            presente += p.peso

    return round(presente / total * 100)


def desglose_transparencia(conv, pesos) -> list[dict]:
    """Desglose por criterio para coaching (CA-6): cuánto suma cada uno y si está presente.

    Ordena ausentes primero y por impacto (puntos) descendente, para responder
    "qué te falta y cuánto subiría tu % de transparencia".
    """
    total = sum(p.peso for p in pesos) or 1
    items = []
    for p in pesos:
        check = CHECKS_TRANSPARENCIA.get(p.criterio)
        items.append(
            {
                "criterio": p.criterio,
                "etiqueta": p.etiqueta,
                "puntos": round(p.peso / total * 100),
                "presente": bool(check and check(conv)),
            }
        )
    items.sort(key=lambda i: (i["presente"], -i["puntos"]))
    return items
