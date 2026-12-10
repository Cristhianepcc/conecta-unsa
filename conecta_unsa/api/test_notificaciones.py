from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.notificaciones.models import Notificacion


class NotificacionesRESTTests(TestCase):
    def test_get_cuenta_todo_el_canal_y_patch_solo_marca_propias(self):
        usuario = get_user_model().objects.create_user("notificaciones_rest")
        otro = get_user_model().objects.create_user("notificaciones_ajenas")
        ajena = Notificacion.objects.create(usuario=otro, mensaje="Ajena")
        avisos = Notificacion.objects.bulk_create([
            Notificacion(usuario=usuario, tipo="general", mensaje=f"Aviso {i}") for i in range(51)
        ])
        cliente = APIClient()
        cliente.credentials(HTTP_AUTHORIZATION=f"Bearer {RefreshToken.for_user(usuario).access_token}")
        respuesta = cliente.get(reverse("api_v1:notificaciones"), {"canal": "institucionales"}).json()["data"]
        self.assertEqual(len(respuesta["items"]), 50)
        self.assertEqual(respuesta["sin_leer"], 51)
        url = reverse("api_v1:notificaciones-lectura")
        self.assertEqual(cliente.patch(url, {"ids": []}, format="json").json()["data"]["actualizadas"], 0)
        lectura = cliente.patch(url, {"ids": [avisos[0].pk, ajena.pk]}, format="json").json()["data"]
        self.assertEqual(lectura, {"actualizadas": 1, "sin_leer": 50})
        ajena.refresh_from_db()
        self.assertFalse(ajena.leido)
