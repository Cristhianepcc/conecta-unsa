import json
from io import BytesIO
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.empresas.models import Empresa


class EmpresasRESTTests(TestCase):
    def datos(self):
        return {
            "empresa": {"ruc": "20122446688", "razon_social": "Entidad de prueba"},
            "reclutador": {
                "username": "reclutador_api", "password1": "Clave-sintetica-43", "password2": "Clave-sintetica-43",
                "nombres": "Equipo", "ap_paterno": "Prueba",
            },
        }

    def registrar(self, datos=None):
        return APIClient().post(reverse("api_v1:empresas"), datos or self.datos(), format="json")

    def cliente_empresa(self):
        usuario = get_user_model().objects.get(username="reclutador_api")
        token = RefreshToken.for_user(usuario).access_token
        cliente = APIClient()
        cliente.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        return cliente

    def test_registro_atomico_y_dashboard_pendiente(self):
        entrada = self.datos()
        entrada["reclutador"]["password2"] = "otra-clave"
        self.assertEqual(self.registrar(entrada).status_code, 400)
        self.assertFalse(Empresa.objects.exists())
        creado = self.registrar()
        self.assertEqual(creado.status_code, 201)
        self.assertEqual(creado.json()["data"]["estado"], "pendiente")
        panel = self.cliente_empresa().get(reverse("api_v1:empresa-dashboard")).json()["data"]
        self.assertIsNone(panel["metricas"])
        self.assertEqual(panel["convocatorias"], [])
        entrada = self.datos()
        entrada["empresa"]["ruc"] = "20122446689"
        entrada["reclutador"]["username"] = entrada["reclutador"]["username"].upper()
        self.assertEqual(self.registrar(entrada).status_code, 400)
        self.assertEqual(Empresa.objects.count(), 1)

    def test_multipart_y_eliminacion_de_imagen(self):
        directorio = self.enterContext(TemporaryDirectory())
        self.enterContext(override_settings(MEDIA_ROOT=directorio))
        self.assertEqual(self.registrar().status_code, 201)
        cliente = self.cliente_empresa()
        archivo = BytesIO()
        Image.new("RGB", (16, 16), "blue").save(archivo, format="PNG")
        url = reverse("api_v1:empresa-me")
        respuesta = cliente.patch(url, {
            "empresa": json.dumps({"descripcion": "Descripción pública"}),
            "logo_img": SimpleUploadedFile("muestra.png", archivo.getvalue(), content_type="image/png"),
        }, format="multipart")
        self.assertEqual(respuesta.status_code, 200)
        logo = Empresa.objects.get().logo_img
        self.assertTrue(logo.storage.exists(logo.name))
        with self.captureOnCommitCallbacks(execute=True):
            eliminado = cliente.patch(url, {"logo_img": None}, format="json")
        self.assertEqual(eliminado.status_code, 200)
        self.assertFalse(logo.storage.exists(logo.name))
        self.assertEqual(cliente.patch(url, {"ruc": "20122446689"}, format="json").status_code, 400)
