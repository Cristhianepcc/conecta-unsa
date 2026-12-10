"""Validación de destinos y preparación de enlaces de postulación en REST."""

from urllib.parse import quote

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator, validate_email


_validar_url_web = URLValidator(schemes=["http", "https"])


def tipo_destino(valor):
    if not valor:
        return None
    try:
        _validar_url_web(valor)
    except ValidationError:
        try:
            validate_email(valor)
        except ValidationError:
            return None
        return "correo"
    return "web"


def mailto(destino, titulo, empresa):
    asunto = quote(f"Postulación: {titulo} — {empresa}")
    cuerpo = quote(
        "Estimados,\n\nAdjunto mi CV para postular a esta convocatoria publicada en "
        "CONECTA UNSA.\n\nSaludos cordiales."
    )
    return f"mailto:{quote(destino, safe='@')}?subject={asunto}&body={cuerpo}"
