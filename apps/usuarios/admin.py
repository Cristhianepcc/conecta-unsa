from django import forms
from django.contrib import admin

from apps.taxonomia.aplicacion.catalogo import carreras_activas, carreras_por_ids

from .models import Credencial, Perfil, PerfilTalento


def _opciones_carreras(ids_historicos):
    fichas = {carrera.id: carrera.nombre for carrera in carreras_activas()}
    fichas.update({carrera.id: carrera.nombre for carrera in carreras_por_ids(ids_historicos).values()})
    return list(fichas.items())


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ("user", "rol", "consentimiento_datos", "perfil_completo", "creado_en")
    list_filter = ("rol", "consentimiento_datos", "perfil_completo")
    search_fields = ("user__username", "user__email")


class CredencialInline(admin.TabularInline):
    model = Credencial
    extra = 0


class PerfilTalentoAdminForm(forms.ModelForm):
    carrera_id = forms.TypedChoiceField(coerce=int, empty_value=None, label="Carrera", required=False)
    carreras_extra = forms.TypedMultipleChoiceField(
        coerce=int, label="Carreras extra de interés", required=False,
    )

    class Meta:
        model = PerfilTalento
        fields = (
            "usuario", "carrera_id", "carreras_extra", "estado_academico",
            "identidad_verificada", "identidad_verificada_en", "dni",
            "categorias_silenciadas", "tipos_preferidos", "frecuencia",
            "cred_activa", "cred_slug",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        extras = list(self.instance.carreras_extra.values_list("carrera_id", flat=True)) if self.instance.pk else []
        self.fields["carrera_id"].choices = [("", "---------"), *_opciones_carreras([self.instance.carrera_id])]
        self.fields["carreras_extra"].choices = _opciones_carreras(extras)
        self.initial["carreras_extra"] = extras


@admin.register(PerfilTalento)
class PerfilTalentoAdmin(admin.ModelAdmin):
    form = PerfilTalentoAdminForm

    @admin.display(description="carrera", ordering="carrera_id")
    def carrera(self, perfil):
        carrera = carreras_por_ids([perfil.carrera_id]).get(perfil.carrera_id)
        return carrera.nombre if carrera else None

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        extras = form.instance.carreras_extra
        ids = form.cleaned_data["carreras_extra"]
        extras.exclude(carrera_id__in=ids).delete()
        for carrera_id in ids:
            extras.get_or_create(carrera_id=carrera_id)

    list_display = ("usuario", "carrera", "estado_academico", "cred_activa", "cred_slug")
    list_filter = ("estado_academico", "cred_activa")
    search_fields = ("usuario__username", "usuario__email")
    inlines = [CredencialInline]


@admin.register(Credencial)
class CredencialAdmin(admin.ModelAdmin):
    list_display = ("perfil", "tipo", "detalle", "fuente", "visible_para_empresas")
    list_filter = ("tipo", "fuente", "visible_para_empresas")
