from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from rest_framework_simplejwt.tokens import RefreshToken

from apps.taxonomia.models import Carrera


class CatalogosRESTTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_taxonomia")
        cls.usuario = get_user_model().objects.create_user("talento_catalogo")

    def get(self, nombre, query=None):
        token = RefreshToken.for_user(self.usuario).access_token
        return self.client.get(reverse(f"api_v1:{nombre}"), query, HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_catalogo_requiere_bearer_y_excluye_carreras_inactivas(self):
        self.assertEqual(self.client.get(reverse("api_v1:taxonomia")).status_code, 401)
        carrera = Carrera.objects.first()
        Carrera.objects.filter(pk=carrera.pk).update(activa=False)
        data = self.get("taxonomia").json()["data"]
        ids = {c["id"] for c in data["carreras"]}
        self.assertNotIn(carrera.pk, ids)
        self.assertTrue(all(set(g["carrera_ids"]) <= ids for g in data["grupos_afines"]))

    def test_dni_distingue_formato_ausencia_coincidencia_y_rol(self):
        self.assertIn("dni", self.get("validar-dni", {"dni": "abc"}).json()["error"]["campos"])
        self.assertEqual(self.get("validar-dni", {"dni": "00000000"}).json()["data"]["estado"], "no_encontrado")
        self.assertEqual(self.get("validar-dni", {"dni": "12345678"}).json()["data"]["fuente"], "UNSA")
        self.usuario.perfil.rol = "reclutador"
        self.usuario.perfil.save()
        self.assertEqual(self.get("validar-dni", {"dni": "12345678"}).status_code, 403)
        self.client.force_login(self.usuario)
        self.assertEqual(self.client.get(reverse("api_v1:validar-dni"), {"dni": "abc"}).status_code, 401)
