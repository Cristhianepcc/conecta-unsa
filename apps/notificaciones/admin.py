from django import forms
from django.contrib import admin
from django.db.models import Count

from apps.convocatorias.aplicacion.consultas import candidata_por_id

from .models import ConvocatoriaEnviada, Notificacion, ResumenSemanalLog


@admin.register(Notificacion)
class NotificacionAdmin(admin.ModelAdmin):
    list_display = ("usuario", "tipo", "mensaje", "leido", "creado_en")
    list_filter = ("tipo", "leido")
    search_fields = ("usuario__username", "usuario__email", "mensaje")


class ConvocatoriaEnviadaForm(forms.ModelForm):
    class Meta:
        model = ConvocatoriaEnviada
        fields = ("convocatoria_id",)

    def clean_convocatoria_id(self):
        convocatoria_id = self.cleaned_data["convocatoria_id"]
        if candidata_por_id(convocatoria_id) is None:
            raise forms.ValidationError("La convocatoria no existe.")
        return convocatoria_id


class ConvocatoriaEnviadaInline(admin.TabularInline):
    model = ConvocatoriaEnviada
    form = ConvocatoriaEnviadaForm
    extra = 0


@admin.register(ResumenSemanalLog)
class ResumenSemanalLogAdmin(admin.ModelAdmin):
    list_display = ("usuario", "enviado_en", "_n")
    search_fields = ("usuario__username", "usuario__email")

    inlines = (ConvocatoriaEnviadaInline,)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(total_envios=Count("envios"))

    @admin.display(description="n.º convocatorias")
    def _n(self, obj):
        return obj.total_envios
