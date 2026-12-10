from django.urls import path

from conecta_unsa.composicion import empresa as panel

from . import views

app_name = "empresas"

urlpatterns = [
    path("dashboard/", panel.dashboard, name="dashboard"),
    path("publicar/", panel.publicar, name="publicar"),
    path("perfil/", views.editar_perfil, name="editar_perfil"),
    path("convocatoria/<int:pk>/editar/", panel.editar_convocatoria, name="editar"),
    path("registro/", views.registro, name="registro"),
    path("registro/exito/", views.registro_exito, name="registro_exito"),
]
