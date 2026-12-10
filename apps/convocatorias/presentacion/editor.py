"""Adapta la ficha pública al formulario HTML gestionado por Convocatorias."""
from apps.convocatorias.aplicacion.editor import CAMPOS_EDITABLES
from apps.convocatorias.forms import ConvocatoriaForm


def formulario_editor(datos=None, ficha=None):
    inicial = {}
    if ficha:
        inicial = {campo: getattr(ficha, campo) for campo in CAMPOS_EDITABLES}
        inicial["carreras_objetivo"] = ficha.carreras_ids
    return ConvocatoriaForm(datos, initial=inicial)


def campos_limpios(formulario):
    datos = formulario.cleaned_data
    return {campo: datos[campo] for campo in CAMPOS_EDITABLES}, datos["carreras_objetivo"]
