"""Adaptador Django para entregar el resumen por correo."""

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string


def enviar_resumen(destinatario, convocatorias) -> None:
    asunto = "Tu resumen semanal de oportunidades — CONECTA UNSA"
    contexto = {"usuario": destinatario, "convocatorias": convocatorias}
    html = render_to_string("notificaciones/resumen_email.html", contexto)
    texto = render_to_string("notificaciones/resumen_email.txt", contexto)
    correo = EmailMultiAlternatives(asunto, texto, settings.DEFAULT_FROM_EMAIL, [destinatario.correo])
    correo.attach_alternative(html, "text/html")
    correo.send()
