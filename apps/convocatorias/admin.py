from django import forms
from django.contrib import admin

from apps.empresas.aplicacion.contratos import buscar_empresa_ids, opciones_empresa
from apps.taxonomia.aplicacion.catalogo import carreras_catalogadas

from .models import Convocatoria


class ConvocatoriaAdminForm(forms.ModelForm):
    empresa_id = forms.TypedChoiceField(coerce=int, label="Empresa")
    carreras_objetivo = forms.TypedMultipleChoiceField(
        coerce=int, required=False, label="Carreras objetivo", widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Convocatoria
        fields = (
            "empresa_id", "creada_por", "tipo", "estado",
            "titulo", "descripcion", "modalidad", "ubicacion", "duracion_estimada", "fecha_limite",
            "medio_postulacion", "email_contacto", "no_discriminacion", "carreras_objetivo",
            "subvencion_remuneracion", "jornada_horas", "requiere_convenio", "ciclo_minimo",
            "tiempo_egreso_meses", "regimen", "bases_url", "cronograma", "entidad_otorgante",
            "no_vinculo", "incluye_seguro", "banda_salarial_min", "banda_salarial_max",
            "salario_confidencial", "vacantes", "beneficios", "discapacidad", "transparencia_pct",
            "comentario_revision", "fecha_publicacion",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["empresa_id"].choices = opciones_empresa()
        self.fields["carreras_objetivo"].choices = [
            (carrera.id, carrera.nombre) for carrera in carreras_catalogadas()
        ]
        if self.instance.pk:
            self.initial["carreras_objetivo"] = list(
                self.instance.vinculos_carrera.values_list("carrera_id", flat=True)
            )

    def _save_m2m(self):
        super()._save_m2m()
        self.instance.reemplazar_carreras_objetivo(self.cleaned_data["carreras_objetivo"])


@admin.register(Convocatoria)
class ConvocatoriaAdmin(admin.ModelAdmin):
    list_display = (
        "titulo", "empresa", "tipo", "estado", "transparencia_pct", "creada_por", "creada_en"
    )
    list_filter = ("estado", "tipo", "creada_por", "modalidad")
    form = ConvocatoriaAdminForm
    search_fields = ("titulo",)

    def get_search_results(self, request, queryset, search_term):
        resultados, duplicados = super().get_search_results(request, queryset, search_term)
        if search_term:
            resultados |= queryset.filter(empresa_id__in=buscar_empresa_ids(search_term))
        return resultados, duplicados
    readonly_fields = ("transparencia_pct", "creada_en", "actualizada_en")
    fieldsets = (
        ("Origen", {"fields": ("empresa_id", "creada_por", "tipo", "estado")}),
        ("Nivel 1 — Fundamentales", {
            "fields": ("titulo", "descripcion", "modalidad", "ubicacion",
                       "duracion_estimada", "fecha_limite", "medio_postulacion",
                       "email_contacto", "no_discriminacion", "carreras_objetivo"),
        }),
        ("Nivel 2 — Según tipo", {
            "classes": ("collapse",),
            "fields": ("subvencion_remuneracion", "jornada_horas", "requiere_convenio",
                       "ciclo_minimo", "tiempo_egreso_meses", "regimen", "bases_url",
                       "cronograma", "entidad_otorgante", "no_vinculo", "incluye_seguro"),
        }),
        ("Nivel 3 — Opcionales", {
            "classes": ("collapse",),
            "fields": ("banda_salarial_min", "banda_salarial_max", "salario_confidencial",
                       "vacantes", "beneficios", "discapacidad"),
        }),
        ("Calculado", {"fields": ("transparencia_pct", "creada_en", "actualizada_en")}),
    )

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        obj.recalcular_transparencia()
