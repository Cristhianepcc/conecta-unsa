# --- Enumeraciones ----------------------------------------------------------
MODALIDAD_PRESENCIAL = "presencial"
MODALIDAD_REMOTO = "remoto"
MODALIDAD_HIBRIDO = "hibrido"
MODALIDADES = [
    (MODALIDAD_PRESENCIAL, "Presencial"),
    (MODALIDAD_REMOTO, "Remoto"),
    (MODALIDAD_HIBRIDO, "Híbrido"),
]

CREADA_POR_EMPRESA = "empresa"
CREADA_POR_ADMIN = "admin"
CREADA_POR = [
    (CREADA_POR_EMPRESA, "Empresa"),
    (CREADA_POR_ADMIN, "Administrativo"),
]

ESTADO_BORRADOR = "borrador"
ESTADO_PENDIENTE = "pendiente"
ESTADO_PUBLICADA = "publicada"
ESTADO_OBSERVADA = "observada"
ESTADO_RECHAZADA = "rechazada"
ESTADO_CADUCADA = "caducada"
ESTADOS = [
    (ESTADO_BORRADOR, "Borrador"),
    (ESTADO_PENDIENTE, "Pendiente de revisión"),
    (ESTADO_PUBLICADA, "Publicada"),
    (ESTADO_OBSERVADA, "Observada"),
    (ESTADO_RECHAZADA, "Rechazada"),
    (ESTADO_CADUCADA, "Caducada"),
]

# Etiquetas del semáforo de transparencia (modelo-datos.md §6).
TRANSPARENCIA_ALTA = "alta"
TRANSPARENCIA_MEDIA = "media"
TRANSPARENCIA_BAJA = "baja"
