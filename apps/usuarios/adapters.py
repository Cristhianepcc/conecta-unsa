"""Adaptador de alta institucional de allauth."""

from allauth.socialaccount.adapter import DefaultSocialAccountAdapter

from .services import asegurar_perfil


class AdaptadorSocial(DefaultSocialAccountAdapter):
    """Asegura el Perfil al registrarse vía Google (primer ingreso)."""

    def save_user(self, request, sociallogin, form=None):
        user = super().save_user(request, sociallogin, form=form)
        asegurar_perfil(user)
        return user
