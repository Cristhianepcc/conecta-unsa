from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework_simplejwt.tokens import RefreshToken

from apps.convocatorias.models import Convocatoria, ESTADO_PUBLICADA
from apps.empresas.models import Empresa


class FeedRESTTests(TestCase):
    def test_publica_fichas_minimas_y_valida_filtros(self):
        usuario = get_user_model().objects.create_user("matching_rest")
        empresa = Empresa.objects.create(ruc="22000000001", razon_social="Ejemplo")
        conv = Convocatoria.objects.create(
            empresa_id=empresa.pk, titulo="Ejemplo", tipo="empleo", estado=ESTADO_PUBLICADA,
            email_contacto="reservado@example.invalid",
        )
        url = reverse("api_v1:matching-feed")
        token = RefreshToken.for_user(usuario).access_token
        headers = {"HTTP_AUTHORIZATION": f"Bearer {token}"}
        self.assertEqual(self.client.get(url, {"orden": "desconocido"}, **headers).status_code, 400)
        respuesta = self.client.get(url, {"tipo": "empleo"}, **headers).json()["data"]
        candidata = respuesta["items"][0]["convocatoria"]
        self.assertEqual(candidata["id"], conv.pk)
        self.assertNotIn("email_contacto", candidata)
        self.assertEqual(respuesta["resumen_n"], 1)
