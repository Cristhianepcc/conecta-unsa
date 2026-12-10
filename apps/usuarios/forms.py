from django import forms

from apps.taxonomia.aplicacion.catalogo import carreras_activas, carreras_por_ids

from .models import (
    FRECUENCIAS,
    Credencial,
)
from apps.core import constants


class ConsentimientoForm(forms.Form):
    """Consentimiento informado de datos (Ley 29733 / NFR-PRIV-1)."""

    consentimiento = forms.BooleanField(
        required=True,
        label="Acepto el tratamiento de mis datos personales conforme a la Ley 29733 "
        "y la Política de Privacidad de CONECTA UNSA.",
        error_messages={"required": "Debes aceptar el tratamiento de datos para continuar."},
    )


class CompletarPerfilForm(forms.Form):
    """Primer ingreso: DNI (valida con la UNSA) o carrera + estado autodeclarados + consentimiento.

    `carrera`/`estado_academico` son opcionales aquí: si el DNI valida contra el
    padrón UNSA, la vista los toma del resultado verificado; si no, exige que el
    egresado los declare (validación en la vista, no en el form).
    """

    dni = forms.CharField(
        label="DNI",
        max_length=8,
        required=False,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Ingresa tu DNI — validaremos tu carrera con la UNSA",
                "inputmode": "numeric",
                "pattern": "[0-9]{8}",
                "autocomplete": "off",
            }
        ),
    )
    carrera = forms.TypedChoiceField(coerce=int, empty_value=None, label="Carrera", required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["carrera"].choices = opciones_carreras(leyenda="Selecciona tu carrera")
    estado_academico = forms.ChoiceField(
        choices=constants.ESTADOS_ACADEMICOS, label="Estado académico", required=False,
    )
    consentimiento = forms.BooleanField(
        required=True,
        label="Acepto el tratamiento de mis datos personales (Ley 29733).",
        error_messages={"required": "Debes aceptar el tratamiento de datos para continuar."},
    )
    consentimiento_matching = forms.BooleanField(
        required=True,
        label="Autorizo el uso de mi carrera y credenciales para el matching inteligente.",
        error_messages={
            "required": "Debes autorizar el uso de tus datos para el matching para continuar."
        },
    )
    consentimiento_credencial_publica = forms.BooleanField(
        required=False,
        label="Quiero activar mi credencial pública (opcional; puedo cambiarlo luego).",
    )


def opciones_carreras(ids_historicos=(), *, leyenda=None):
    fichas = {carrera.id: carrera.nombre for carrera in carreras_activas()}
    fichas.update({
        carrera.id: carrera.nombre for carrera in carreras_por_ids(ids_historicos).values()
    })
    opciones = list(fichas.items())
    return [("", leyenda), *opciones] if leyenda is not None else opciones


class PreferenciasForm(forms.Form):
    """Carreras por ID y preferencias personales del perfil."""

    carrera = forms.TypedChoiceField(coerce=int, empty_value=None, label="Carrera", required=False)
    estado_academico = forms.ChoiceField(
        choices=[("", "---------"), *constants.ESTADOS_ACADEMICOS],
        label="Estado académico", required=False,
    )
    carreras_extra = forms.TypedMultipleChoiceField(
        coerce=int, label="Carreras extra de interés", required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    frecuencia = forms.ChoiceField(choices=FRECUENCIAS, label="Frecuencia de notificación")

    def __init__(self, *args, instance, **kwargs):
        self.instance = instance
        extras = list(instance.carreras_extra.values_list("carrera_id", flat=True))
        super().__init__(*args, initial={
            "carrera": instance.carrera_id,
            "estado_academico": instance.estado_academico,
            "carreras_extra": extras,
            "frecuencia": instance.frecuencia,
        }, **kwargs)
        self.fields["carrera"].choices = opciones_carreras([instance.carrera_id], leyenda="---------")
        self.fields["carreras_extra"].choices = opciones_carreras(extras)


class CredencialForm(forms.ModelForm):
    """Alta/edición de credenciales autodeclaradas."""

    class Meta:
        model = Credencial
        fields = ["tipo", "detalle", "visible_para_empresas"]
