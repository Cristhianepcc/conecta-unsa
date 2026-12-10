from django.urls import path, re_path

from . import autenticacion
from .base import ruta_inexistente


app_name = "api_v1"
urlpatterns = [
    path("auth/empresa/", autenticacion.Empresa.as_view(), name="auth-empresa"),
    path("auth/institucional/", autenticacion.Institucional.as_view(), name="auth-institucional"),
    path("auth/refresh/", autenticacion.Renovar.as_view(), name="auth-refresh"),
    path("auth/logout/", autenticacion.Cerrar.as_view(), name="auth-logout"),
    path("usuarios/me/", autenticacion.Identidad.as_view(), name="usuarios-me"),
    re_path(r"^.*$", ruta_inexistente),
]
