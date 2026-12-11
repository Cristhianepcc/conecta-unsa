"""Entrada de la SPA, API v1, autenticación, media y administración técnica."""

from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve as media_serve

from . import frontend

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
    path("api/v1/", include("conecta_unsa.api.urls")),
    path("frontend/seguridad/", frontend.seguridad, name="frontend-seguridad"),
    path("frontend/continuar/", frontend.continuar, name="frontend-continuar"),
    path("frontend/acceso/", frontend.redireccion, {"pantalla": "login"}, name="frontend-acceso"),
    re_path(r"^media/(?P<path>.*)$", media_serve, {"document_root": settings.MEDIA_ROOT}, name="media"),
    path("", frontend.shell, name="frontend"),
    path("<str:archivo>", frontend.archivo, name="frontend-archivo"),
]

# Los marcadores y enlaces persistidos siguen llegando a pantallas de la SPA.
# Las mutaciones de la antigua interfaz carecen de rutas públicas.
_REDIRECCIONES = {
    "app/": "",
    "como-funciona/": "como-funciona",
    "privacidad/": "privacidad",
    "terminos/": "terminos",
    "usuarios/ayuda/": "ayuda",
    "usuarios/login/": "login",
    "usuarios/completar-perfil/": "perfil",
    "usuarios/dashboard/": "feed",
    "usuarios/guardadas/": "guardadas",
    "usuarios/historial/": "historial",
    "usuarios/perfil/": "perfil",
    "usuarios/perfil/credencial-publica/": "credencial",
    "usuarios/credencial/<slug:identificador>/": "credenciales-publicas",
    "convocatorias/<int:identificador>/": "convocatorias",
    "empresas/registro/": "registro",
    "empresas/registro/exito/": "registro/exito",
    "empresas/dashboard/": "empresa",
    "empresas/perfil/": "empresa/perfil",
    "empresas/publicar/": "empresa/convocatorias/nueva",
    "empresas/convocatoria/<int:identificador>/editar/": "empresa/convocatorias",
    "notificaciones/": "notificaciones",
    "notificaciones/institucionales/": "comunicados",
    "panel-admin/": "moderacion",
    "panel-admin/convocatoria/<int:identificador>/": "moderacion",
}
urlpatterns += [
    path(ruta, frontend.redireccion, {"pantalla": pantalla})
    for ruta, pantalla in _REDIRECCIONES.items()
]
