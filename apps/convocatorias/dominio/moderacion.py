from .estados import (
    ESTADO_BORRADOR, ESTADO_CADUCADA, ESTADO_OBSERVADA, ESTADO_PENDIENTE,
    ESTADO_PUBLICADA, ESTADO_RECHAZADA,
)


TRANSICIONES = {
    ESTADO_BORRADOR: {ESTADO_PENDIENTE},
    ESTADO_PENDIENTE: {ESTADO_PUBLICADA, ESTADO_OBSERVADA, ESTADO_RECHAZADA},
    ESTADO_PUBLICADA: {ESTADO_OBSERVADA, ESTADO_CADUCADA},
    ESTADO_OBSERVADA: {ESTADO_PENDIENTE, ESTADO_RECHAZADA},
    ESTADO_RECHAZADA: set(),
    ESTADO_CADUCADA: set(),
}


class TransicionInvalida(Exception):
    pass


def validar_transicion(estado, nuevo):
    if nuevo not in TRANSICIONES.get(estado, set()):
        raise TransicionInvalida(f"No se puede pasar de «{estado}» a «{nuevo}».")
