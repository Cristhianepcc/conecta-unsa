"""Emite un comunicado institucional (in-app) a los egresados.

Uso:
    python manage.py mensaje_institucional "Texto del comunicado" [--url /ruta/]

El mensaje aparece en la bandeja «Mensajes institucionales» de cada egresado.
"""

from django.core.management.base import BaseCommand

from apps.notificaciones.models import TIPO_GENERAL
from apps.notificaciones.aplicacion.avisos import notificar
from apps.usuarios.aplicacion.contratos import destinatarios_con_talento


class Command(BaseCommand):
    help = "Envía un comunicado institucional in-app a todos los egresados."

    def add_arguments(self, parser):
        parser.add_argument("mensaje", help="Texto del comunicado")
        parser.add_argument("--url", default="", help="Enlace opcional (Ver más)")

    def handle(self, *args, **opts):
        mensaje = opts["mensaje"]
        url = opts["url"]
        n = 0
        for destinatario in destinatarios_con_talento("comunicado"):
            notificar(destinatario.usuario_id, mensaje, tipo=TIPO_GENERAL, url=url)
            n += 1
        self.stdout.write(self.style.SUCCESS(f"Comunicado enviado a {n} egresado(s)."))
