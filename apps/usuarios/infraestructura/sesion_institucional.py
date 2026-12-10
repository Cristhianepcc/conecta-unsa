"""Procedencia del login social, registrada en la sesión Django del servidor."""

from allauth.account.models import EmailAddress
from allauth.account.signals import user_logged_in as allauth_login
from django.conf import settings
from django.contrib.auth.signals import user_logged_in as django_login
from django.dispatch import receiver


CLAVE_SESION = "conecta.google_institucional"


@receiver(django_login, dispatch_uid="conecta_borrar_procedencia_google")
def borrar_procedencia_google(sender, request, **kwargs):
    if request is not None:
        request.session.pop(CLAVE_SESION, None)


@receiver(allauth_login, dispatch_uid="conecta_procedencia_google")
def registrar_procedencia_google(sender, request, user, sociallogin=None, **kwargs):
    if sociallogin is None or sociallogin.account.provider != "google":
        return
    dominio = settings.GOOGLE_INSTITUTIONAL_DOMAIN
    if (sociallogin.account.extra_data.get("hd") or "").lower() != dominio:
        return
    correo = (user.email or "").casefold()
    verificado = any(
        direccion.verified and direccion.email.casefold() == correo
        for direccion in sociallogin.email_addresses
    )
    if verificado and correo.endswith(f"@{dominio}"):
        request.session[CLAVE_SESION] = {"usuario_id": user.pk, "correo": correo}


def sesion_institucional_verificada(request, usuario):
    marca = request.session.get(CLAVE_SESION)
    if not usuario.is_authenticated or not usuario.is_active or not marca:
        return False
    correo = (usuario.email or "").casefold()
    return (
        marca == {"usuario_id": usuario.pk, "correo": correo}
        and correo.endswith(f"@{settings.GOOGLE_INSTITUTIONAL_DOMAIN}")
        and EmailAddress.objects.filter(user_id=usuario.pk, email__iexact=correo, verified=True).exists()
    )
