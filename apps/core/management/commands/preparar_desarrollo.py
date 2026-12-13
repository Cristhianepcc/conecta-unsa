"""Migraciones y semillas base para el arranque de desarrollo."""

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction


class Command(BaseCommand):
    help = "Aplica migraciones y prepara datos locales, preservando la configuración existente."

    def add_arguments(self, parser):
        modo = parser.add_mutually_exclusive_group()
        modo.add_argument("--solo-migraciones", action="store_true")
        modo.add_argument("--demo", action="store_true")

    def handle(self, *args, **options):
        if not settings.DEBUG or connection.vendor != "postgresql":
            raise CommandError("Este comando requiere PostgreSQL en un entorno de desarrollo.")
        if options["demo"] and not settings.DEMO_MODE:
            raise CommandError("Activa DEMO_MODE para cargar la demostración.")

        # El mismo bloqueo serializa dos arranques y una migración manual en la base local.
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_lock(%s)", [88011001])
            try:
                call_command("migrate", interactive=False)
                if not options["solo_migraciones"]:
                    with transaction.atomic():
                        if options["demo"]:
                            call_command("seed_demo", local=True)
                        else:
                            for comando in ("seed_taxonomia", "seed_config", "seed_elegibilidad"):
                                call_command(comando, solo_faltantes=True)
            finally:
                cursor.execute("SELECT pg_advisory_unlock(%s)", [88011001])
