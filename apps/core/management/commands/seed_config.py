"""Siembra la configuración-como-datos base: parámetros legales y pesos de
transparencia (modelo-datos.md §4 y §6). Idempotente.

La matriz de elegibilidad (ReglaElegibilidad) la siembra la feature 05-matching.
"""

from django.core.management.base import BaseCommand

from apps.core import constants
from apps.core.models import ParametroLegal, PesoTransparencia


class Command(BaseCommand):
    help = "Siembra ParametroLegal y PesoTransparencia base. Idempotente."

    def add_arguments(self, parser):
        parser.add_argument("--solo-faltantes", action="store_true")

    def handle(self, *args, **options):
        metodo = "get_or_create" if options["solo_faltantes"] else "update_or_create"
        for clave, valor, descripcion in constants.PARAMETROS_LEGALES_BASE:
            getattr(ParametroLegal.objects, metodo)(
                clave=clave, defaults={"valor": valor, "descripcion": descripcion}
            )

        for criterio, etiqueta, peso in constants.CRITERIOS_TRANSPARENCIA:
            getattr(PesoTransparencia.objects, metodo)(
                criterio=criterio, defaults={"etiqueta": etiqueta, "peso": peso}
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Config sembrada: {ParametroLegal.objects.count()} parámetros legales, "
                f"{PesoTransparencia.objects.count()} pesos de transparencia."
            )
        )
