from django.urls import path

from conecta_unsa.composicion.convocatoria import detalle_convocatoria

from . import views

app_name = "convocatorias"

urlpatterns = [
    path("<int:pk>/", detalle_convocatoria, name="detalle"),
    path("<int:pk>/postular/", views.postular, name="postular"),
    path("<int:pk>/guardar/", views.guardar, name="guardar"),
]
