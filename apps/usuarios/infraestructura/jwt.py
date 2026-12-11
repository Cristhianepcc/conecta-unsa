"""Emisión y rotación coordinada de refresh tokens de Simple JWT."""

from django.db import transaction
from rest_framework.exceptions import APIException
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed, TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken, UntypedToken
from rest_framework_simplejwt.utils import get_md5_hash_password

from apps.usuarios.aplicacion.demo import demo_habilitada, identidad_demo


class AutenticacionJWT(JWTAuthentication):
    def get_user(self, validated_token):
        usuario = super().get_user(validated_token)
        if identidad_demo(usuario) and not demo_habilitada():
            raise AuthenticationFailed("La sesión de demostración ya no está disponible.")
        return usuario


class RefreshInvalido(ValueError):
    pass


def emitir(usuario):
    refresh = RefreshToken.for_user(usuario)
    return {"access": str(refresh.access_token), "refresh": str(refresh)}


def _bloquear_refresh(raw):
    """Bloquea el registro emitido hasta el commit, antes de consultar su revocación."""
    try:
        token = UntypedToken(raw)
        if token.get(api_settings.TOKEN_TYPE_CLAIM) != RefreshToken.token_type:
            raise RefreshInvalido
        jti = token[api_settings.JTI_CLAIM]
        return OutstandingToken.objects.select_for_update().get(jti=jti), token
    except (OutstandingToken.DoesNotExist, TokenError, KeyError) as error:
        raise RefreshInvalido from error


@transaction.atomic
def renovar(raw):
    emitido, token = _bloquear_refresh(raw)
    usuario = emitido.user
    if (
        usuario is None or not usuario.is_active
        or (identidad_demo(usuario) and not demo_habilitada())
        or token.get(api_settings.REVOKE_TOKEN_CLAIM) != get_md5_hash_password(usuario.password)
    ):
        raise RefreshInvalido
    try:
        serializador = TokenRefreshSerializer(data={"refresh": raw})
        serializador.is_valid(raise_exception=True)
    except (TokenError, APIException) as error:
        raise RefreshInvalido from error
    return serializador.validated_data


@transaction.atomic
def revocar(raw):
    emitido, _ = _bloquear_refresh(raw)
    BlacklistedToken.objects.get_or_create(token=emitido)
