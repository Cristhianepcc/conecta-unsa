"""Validaciones de publicación sobre datos y configuración."""
from apps.core import constants

# Pago esperado por tipo (modelo-datos.md §2, fila «Subvención/Remuneración/Honorario»).
PAGO_SUBVENCION = "subvencion"   # ≥ RMV (referencial mínimo de práctica)
PAGO_RMV = "rmv"                 # sueldo ≥ RMV
PAGO_HONORARIO = "honorario"     # honorario libre
PAGO_BECA = "beca"               # monto de beca
PAGO_BLOQUEADO = "bloqueado"     # voluntariado: sin remuneración (CA-5)

# Reglas por tipo: campos Nivel 2 obligatorios + regla de pago + tope de jornada.
REGLAS_POR_TIPO = {
    constants.TIPO_PRACTICA_PREPROFESIONAL: {
        "requeridos": ["requiere_convenio", "ciclo_minimo"],
        "pago": PAGO_SUBVENCION,
        "tope_jornada_param": "tope_jornada_practica_preprofesional",
    },
    constants.TIPO_PRACTICA_PROFESIONAL: {
        "requeridos": ["requiere_convenio", "tiempo_egreso_meses"],
        "pago": PAGO_SUBVENCION,
        "tope_jornada_param": "tope_jornada_practica_profesional",
    },
    constants.TIPO_TRAINEE: {
        "requeridos": ["regimen"],
        "pago": PAGO_RMV,
        "tope_jornada_param": None,
    },
    constants.TIPO_EMPLEO: {
        "requeridos": ["regimen"],
        "pago": PAGO_RMV,
        "tope_jornada_param": None,
    },
    constants.TIPO_CAS: {
        "requeridos": ["regimen", "bases_url"],
        "pago": PAGO_HONORARIO,
        "tope_jornada_param": None,
    },
    constants.TIPO_VOLUNTARIADO: {
        "requeridos": [],
        "pago": PAGO_BLOQUEADO,
        "tope_jornada_param": None,
    },
    constants.TIPO_BECA: {
        "requeridos": ["entidad_otorgante"],
        "pago": PAGO_BECA,
        "tope_jornada_param": None,
    },
    constants.TIPO_CONSULTORIA: {
        "requeridos": ["regimen"],
        "pago": PAGO_HONORARIO,
        "tope_jornada_param": None,
    },
}

# Etiquetas legibles para los campos requeridos (para mensajes).
ETIQUETAS_CAMPO = {
    "requiere_convenio": "convenio UNSA",
    "ciclo_minimo": "ciclo/semestre mínimo",
    "tiempo_egreso_meses": "tiempo máx. de egreso",
    "regimen": "régimen laboral",
    "bases_url": "bases + cronograma",
    "entidad_otorgante": "entidad otorgante",
}

# Campos Nivel 1 obligatorios para publicar (modelo-datos.md §2, Nivel 1).
CAMPOS_NIVEL_1 = [
    "titulo", "descripcion", "modalidad", "ubicacion", "duracion_estimada",
    "fecha_limite", "medio_postulacion", "email_contacto",
]


def campos_requeridos(tipo: str) -> list[str]:
    """Campos Nivel 2 obligatorios para el `tipo` dado (CA-3)."""
    return list(REGLAS_POR_TIPO.get(tipo, {}).get("requeridos", []))


def _campo_presente(conv, campo: str) -> bool:
    valor = getattr(conv, campo, None)
    if campo == "requiere_convenio":
        # El convenio es obligatorio → debe declararse como requerido (True).
        return valor is True
    if valor is None:
        return False
    if isinstance(valor, str):
        return valor.strip() != ""
    return True


def validar_legal(conv, parametros) -> list[str]:
    """Valida reglas legales por tipo. Devuelve lista de errores (vacía si OK).

    Cubre CA-3 (campos según tipo), CA-4 (pago ≥ RMV) y CA-5 (voluntariado sin pago).
    """
    return [mensaje for mensajes in errores_legales(conv, parametros).values() for mensaje in mensajes]


def errores_legales(conv, parametros) -> dict[str, list[str]]:
    regla = REGLAS_POR_TIPO.get(conv.tipo)
    if not regla:
        return {"tipo": ["Tipo de convocatoria no soportado."]}

    errores = _validar_campos_tipo(conv, regla)
    pago = _validar_pago(conv, regla, parametros)
    jornada = _validar_jornada(conv, regla, parametros)
    if pago:
        errores["subvencion_remuneracion"] = pago
    if jornada:
        errores["jornada_horas"] = jornada
    return errores


def _validar_campos_tipo(conv, regla: dict) -> dict[str, list[str]]:
    errores = {}
    for campo in regla["requeridos"]:
        if not _campo_presente(conv, campo):
            etiqueta = ETIQUETAS_CAMPO.get(campo, campo)
            errores[campo] = [f"Para este tipo es obligatorio: {etiqueta}."]
    return errores


def _validar_pago(conv, regla: dict, parametros) -> list[str]:
    errores = []
    pago = regla["pago"]
    monto = conv.subvencion_remuneracion

    if pago == PAGO_BLOQUEADO and (
        (monto and monto > 0)
        or conv.banda_salarial_min
        or conv.banda_salarial_max
    ):
        errores.append("El voluntariado no puede ofrecer remuneración.")
    if pago in (PAGO_SUBVENCION, PAGO_RMV) and monto is not None:
        rmv = parametros.rmv
        if rmv and monto < rmv:
            errores.append(
                f"La subvención/remuneración (S/ {monto}) no puede ser menor a la RMV "
                f"vigente (S/ {rmv})."
            )
    return errores


def _validar_jornada(conv, regla: dict, parametros) -> list[str]:
    tope_param = regla["tope_jornada_param"]
    if not tope_param or conv.jornada_horas is None:
        return []
    tope = getattr(parametros, tope_param)
    if tope and conv.jornada_horas > tope:
        return [
            f"La jornada ({conv.jornada_horas} h/sem) excede el tope legal de {tope} h/sem."
        ]
    return []


def faltantes_nivel_1(conv) -> list[str]:
    """Campos Nivel 1 que faltan para poder publicar (CA-2)."""
    faltan = [campo for campo in CAMPOS_NIVEL_1 if not _campo_presente(conv, campo)]
    if not conv.no_discriminacion:  # CA-10
        faltan.append("no_discriminacion")
    return faltan
