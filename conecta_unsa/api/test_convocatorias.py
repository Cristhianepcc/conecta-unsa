from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils.timezone import localdate
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.convocatorias.models import Convocatoria, ESTADO_CADUCADA, ESTADO_PUBLICADA, InteraccionConvocatoria
from apps.empresas.models import ESTADO_ACTIVA, Empresa, Reclutador


class ConvocatoriasRESTTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        usuarios = get_user_model()
        cls.talento = usuarios.objects.create_user("conv_talento")
        cls.cuenta = usuarios.objects.create_user("conv_empresa")
        cls.cuenta.perfil.rol = "reclutador"
        cls.cuenta.perfil.save()
        cls.empresa = Empresa.objects.create(ruc="21000000001", razon_social="Empresa de prueba", estado=ESTADO_ACTIVA)
        Reclutador.objects.create(usuario=cls.cuenta, empresa=cls.empresa)
        cls.otra = Empresa.objects.create(ruc="21000000002", razon_social="Otra empresa", estado=ESTADO_ACTIVA)

    def cliente(self, usuario):
        cliente = APIClient()
        cliente.credentials(HTTP_AUTHORIZATION=f"Bearer {RefreshToken.for_user(usuario).access_token}")
        return cliente

    def campos(self):
        return {
            "tipo": "empleo", "titulo": "Desarrollador de pruebas", "descripcion": "Trabajo de calidad.",
            "modalidad": "hibrido", "ubicacion": "Arequipa", "duracion_estimada": "6 meses",
            "fecha_limite": (localdate() + timedelta(days=12)).isoformat(),
            "medio_postulacion": "https://example.invalid/empleo", "email_contacto": "empresa@example.invalid",
            "no_discriminacion": True, "regimen": "Privado",
        }

    def publicada(self):
        return Convocatoria.objects.create(
            empresa_id=self.empresa.pk, tipo="empleo", titulo="Pública", estado=ESTADO_PUBLICADA,
            salario_confidencial=True, banda_salarial_min="1900.00", banda_salarial_max="3000.00",
            email_contacto="privado@example.invalid", medio_postulacion="https://example.invalid/postular",
        )

    def test_envio_y_edicion_son_atomicos(self):
        cliente = self.cliente(self.cuenta)
        ruta = reverse("api_v1:convocatorias")
        invalida = {**self.campos(), "tipo": "voluntariado", "subvencion_remuneracion": "600.00"}
        self.assertIn("subvencion_remuneracion", cliente.post(ruta, invalida, format="json").json()["error"]["campos"])
        self.assertFalse(Convocatoria.objects.exists())
        creada = cliente.post(ruta, self.campos(), format="json")
        self.assertEqual(creada.status_code, 201)
        self.assertEqual(creada.json()["data"]["estado"], "pendiente")
        convocatoria = Convocatoria.objects.get()
        ruta = reverse("api_v1:convocatoria", args=[convocatoria.pk])
        self.assertEqual(cliente.patch(ruta, {"descripcion": ""}, format="json").status_code, 400)
        convocatoria.refresh_from_db()
        self.assertEqual(convocatoria.descripcion, self.campos()["descripcion"])
        Convocatoria.objects.filter(pk=convocatoria.pk).update(estado=ESTADO_CADUCADA)
        self.assertEqual(cliente.patch(ruta, {"titulo": "Corrección"}, format="json").status_code, 409)

    def test_detalle_reduce_campos_y_el_guardado_es_idempotente(self):
        convocatoria = self.publicada()
        cliente = self.cliente(self.talento)
        detalle = reverse("api_v1:convocatoria", args=[convocatoria.pk])
        ficha = cliente.get(detalle).json()["data"]
        self.assertFalse({"email_contacto", "medio_postulacion", "banda_salarial_min", "banda_salarial_max"} & ficha.keys())
        ruta = reverse("api_v1:guardado", args=[convocatoria.pk])
        for _ in range(2):
            self.assertTrue(cliente.put(ruta, {"guardada": True}, format="json").json()["data"]["guardada"])
        self.assertEqual(InteraccionConvocatoria.objects.filter(tipo="guardada").count(), 1)
        self.assertEqual(cliente.get(reverse("api_v1:historial")).json()["data"][0]["id"], convocatoria.pk)
        Convocatoria.objects.filter(pk=convocatoria.pk).update(estado="pendiente")
        self.assertEqual(cliente.get(detalle).status_code, 404)
        self.assertEqual(cliente.get(reverse("api_v1:guardadas")).json()["data"], [])
        self.assertEqual(cliente.put(ruta, {"guardada": False}, format="json").status_code, 200)

    def test_postulacion_y_propiedad(self):
        convocatoria = self.publicada()
        cliente = self.cliente(self.talento)
        ruta = reverse("api_v1:postulacion", args=[convocatoria.pk])
        self.assertEqual(cliente.post(ruta, {}, format="json").json()["data"]["destino"], convocatoria.medio_postulacion)
        Convocatoria.objects.filter(pk=convocatoria.pk).update(
            fecha_limite=localdate() - timedelta(days=1), empresa_id=self.otra.pk,
        )
        self.assertEqual(cliente.post(ruta, {}, format="json").status_code, 409)
        ajena = self.cliente(self.cuenta).patch(
            reverse("api_v1:convocatoria", args=[convocatoria.pk]), {"titulo": "Cambio"}, format="json",
        )
        self.assertEqual(ajena.status_code, 404)
