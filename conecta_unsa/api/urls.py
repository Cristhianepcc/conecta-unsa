from django.urls import path, re_path

from . import autenticacion, catalogos, empresas, usuarios
from .base import ruta_inexistente


app_name = "api_v1"
urlpatterns = [
    path("auth/empresa/", autenticacion.Empresa.as_view(), name="auth-empresa"),
    path("auth/institucional/", autenticacion.Institucional.as_view(), name="auth-institucional"),
    path("auth/refresh/", autenticacion.Renovar.as_view(), name="auth-refresh"),
    path("auth/logout/", autenticacion.Cerrar.as_view(), name="auth-logout"),
    path("usuarios/me/", autenticacion.Identidad.as_view(), name="usuarios-me"),
    path("usuarios/me/perfil/", usuarios.Perfil.as_view(), name="perfil"),
    path("usuarios/me/preferencias/", usuarios.PreferenciasPropias.as_view(), name="preferencias"),
    path("usuarios/me/credenciales/", usuarios.Credenciales.as_view(), name="credenciales"),
    path("usuarios/me/credenciales/<int:id>/", usuarios.Credencial.as_view(), name="credencial"),
    path("usuarios/me/credencial-publica/", usuarios.CredencialPublicaPropia.as_view(), name="visibilidad"),
    path("usuarios/credenciales-publicas/<slug:slug>/", usuarios.CredencialPublica.as_view(), name="credencial-publica"),
    path("taxonomia/", catalogos.Catalogo.as_view(), name="taxonomia"),
    path("integraciones/validar-dni/", catalogos.ValidarDNI.as_view(), name="validar-dni"),
    path("empresas/", empresas.NuevaEmpresa.as_view(), name="empresas"),
    path("empresas/me/", empresas.EmpresaPropia.as_view(), name="empresa-me"),
    path("empresas/me/dashboard/", empresas.DashboardEmpresa.as_view(), name="empresa-dashboard"),
    re_path(r"^.*$", ruta_inexistente),
]
