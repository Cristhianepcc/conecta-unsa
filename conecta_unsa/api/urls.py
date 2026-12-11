from django.urls import path, re_path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from . import autenticacion, catalogos, convocatorias, core, empresas, matching, notificaciones, usuarios
from .base import ruta_inexistente


app_name = "api_v1"
urlpatterns = [
    path("auth/empresa/", autenticacion.Empresa.as_view(), name="auth-empresa"),
    path("auth/institucional/", autenticacion.Institucional.as_view(), name="auth-institucional"),
    path("auth/refresh/", autenticacion.Renovar.as_view(), name="auth-refresh"),
    path("auth/logout/", autenticacion.Cerrar.as_view(), name="auth-logout"),
    path("auth/demo/", autenticacion.Demo.as_view(), name="auth-demo"),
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
    path("convocatorias/", convocatorias.NuevaConvocatoria.as_view(), name="convocatorias"),
    path("convocatorias/guardadas/", convocatorias.Guardadas.as_view(), name="guardadas"),
    path("convocatorias/historial/", convocatorias.Historial.as_view(), name="historial"),
    path("convocatorias/transparencia/", convocatorias.TransparenciaBorrador.as_view(), name="transparencia-borrador"),
    path("convocatorias/<int:id>/", convocatorias.Convocatoria.as_view(), name="convocatoria"),
    path("convocatorias/<int:id>/edicion/", convocatorias.EdicionConvocatoria.as_view(), name="convocatoria-edicion"),
    path("convocatorias/<int:id>/postulacion/", convocatorias.Postulacion.as_view(), name="postulacion"),
    path("convocatorias/<int:id>/guardado/", convocatorias.Guardado.as_view(), name="guardado"),
    path("matching/feed/", matching.Feed.as_view(), name="matching-feed"),
    path("notificaciones/", notificaciones.Buzon.as_view(), name="notificaciones"),
    path("notificaciones/lectura/", notificaciones.Lectura.as_view(), name="notificaciones-lectura"),
    path("inicio/", core.Inicio.as_view(), name="inicio"),
    path("admin/convocatorias/", core.Bandeja.as_view(), name="bandeja"),
    path("admin/convocatorias/aprobacion-lote/", core.AprobacionLote.as_view(), name="aprobacion-lote"),
    path("admin/convocatorias/<int:id>/", core.Revision.as_view(), name="revision"),
    path("admin/convocatorias/<int:id>/revision/", core.Revisar.as_view(), name="revisar"),
    path("openapi/", SpectacularAPIView.as_view(), name="openapi"),
    path("swagger/", SpectacularSwaggerView.as_view(url_name="api_v1:openapi"), name="swagger"),
    re_path(r"^.*$", ruta_inexistente),
]
