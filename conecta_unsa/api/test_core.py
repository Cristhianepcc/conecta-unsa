from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.convocatorias.models import Convocatoria, ESTADO_OBSERVADA
from apps.core.models import AdminAllowlist
from apps.empresas.models import Empresa, Reclutador
from apps.notificaciones.models import Notificacion


class CoreRESTTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        usuarios = get_user_model()
        cls.admin = usuarios.objects.create_user("admin_rest", email="admin.pruebas@example.invalid")
        AdminAllowlist.objects.create(email=cls.admin.email)
        cls.reclutador = usuarios.objects.create_user("reclutador_moderacion")
        cls.empresa = Empresa.objects.create(ruc="23000000001", razon_social="Empresa de prueba")
        Reclutador.objects.create(usuario=cls.reclutador, empresa=cls.empresa)

    def cliente(self, usuario):
        cliente = APIClient()
        cliente.credentials(HTTP_AUTHORIZATION=f"Bearer {RefreshToken.for_user(usuario).access_token}")
        return cliente

    def test_portada_publica_y_bandeja_requiere_allowlist(self):
        self.assertEqual(self.client.get(reverse("api_v1:inicio")).status_code, 200)
        url = reverse("api_v1:bandeja")
        cliente = self.cliente(self.admin)
        self.assertEqual(cliente.get(url).status_code, 200)
        AdminAllowlist.objects.all().delete()
        self.assertEqual(cliente.get(url).status_code, 403)

    def test_observar_y_lote_informan_transiciones_y_avisos(self):
        conv = Convocatoria.objects.create(
            empresa_id=self.empresa.pk, estado="pendiente", tipo="empleo", titulo="En revisión",
        )
        cliente = self.cliente(self.admin)
        url = reverse("api_v1:revisar", args=[conv.pk])
        self.assertIn("comentario", cliente.post(url, {"accion": "observar"}, format="json").json()["error"]["campos"])
        resultado = cliente.post(url, {"accion": "observar", "comentario": "Completa los datos."}, format="json")
        self.assertEqual(resultado.json()["data"]["estado"], ESTADO_OBSERVADA)
        self.assertEqual(Notificacion.objects.filter(usuario=self.reclutador).count(), 1)
        lote = cliente.post(reverse("api_v1:aprobacion-lote"), {"ids": [conv.pk, conv.pk, 90001]}, format="json")
        self.assertEqual(lote.json()["data"], {
            "aprobadas": [], "omitidas": [
                {"id": conv.pk, "motivo": "estado_invalido"}, {"id": 90001, "motivo": "no_encontrada"},
            ],
        })

    def test_revision_devuelve_empresa_legal_y_candidata_real_solo_al_admin(self):
        campos = {"empresa_id": self.empresa.pk, "tipo": "empleo",
                  "titulo": "Especialista en análisis territorial",
                  "descripcion": "Comparación de informes territoriales y análisis de indicadores."}
        duplicada = Convocatoria.objects.create(estado="publicada", **campos)
        conv = Convocatoria.objects.create(estado="pendiente", **campos)
        url = reverse("api_v1:revision", args=[conv.pk])
        respuesta = self.cliente(self.admin).get(url)
        self.assertEqual(respuesta.status_code, 200)
        datos = respuesta.json()["data"]
        self.assertEqual(datos["convocatoria"]["empresa"]["ruc"], self.empresa.ruc)
        comparacion, = datos["duplicados"]
        self.assertEqual(comparacion["convocatoria_id"], duplicada.pk)
        self.assertEqual(comparacion["convocatoria"]["titulo"], duplicada.titulo)
        self.assertEqual(comparacion["convocatoria"]["estado"], "publicada")
        self.assertTrue(comparacion["convocatoria"]["creada_en"])
        self.assertEqual(self.cliente(self.reclutador).get(url).status_code, 403)
