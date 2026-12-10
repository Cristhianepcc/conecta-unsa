from django import forms
from django.contrib import admin

from apps.empresas.aplicacion.contratos import buscar_empresa_ids, opciones_empresa

from .forms import ConvocatoriaForm

from .models import Convocatoria


class ConvocatoriaAdminForm(ConvocatoriaForm):
    empresa_id = forms.TypedChoiceField(coerce=int, label="Empresa")

    class Meta(ConvocatoriaForm.Meta):
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["empresa_id"].choices = opciones_empresa()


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
