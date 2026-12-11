from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils.timezone import localdate
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.convocatorias.models import Convocatoria, ESTADO_CADUCADA, ESTADO_PUBLICADA, InteraccionConvocatoria
from apps.empresas.models import ESTADO_ACTIVA, Empresa, Reclutador
from apps.notificaciones.models import Notificacion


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

    def test_edicion_lee_datos_privados_solo_para_su_empresa_sin_registrar_vista(self):
        convocatoria = self.publicada()
        url = reverse("api_v1:convocatoria-edicion", args=[convocatoria.pk])
        respuesta = self.cliente(self.cuenta).get(url)
        self.assertEqual(respuesta.status_code, 200)
        ficha = respuesta.json()["data"]
        self.assertEqual(ficha["email_contacto"], convocatoria.email_contacto)
        self.assertEqual(ficha["medio_postulacion"], convocatoria.medio_postulacion)
        self.assertEqual(ficha["banda_salarial_min"], "1900.00")
        self.assertEqual(self.cliente(self.talento).get(url).status_code, 403)
        Convocatoria.objects.filter(pk=convocatoria.pk).update(empresa_id=self.otra.pk)
        self.assertEqual(self.cliente(self.cuenta).get(url).status_code, 404)
        self.assertFalse(InteraccionConvocatoria.objects.exists())

    def test_borrador_evaluado_con_reglas_del_servidor_sin_escrituras(self):
        convocatoria = self.publicada()
        url = reverse("api_v1:transparencia-borrador")
        cliente = self.cliente(self.cuenta)
        antes = cliente.post(url, {}, format="json").json()["data"]
        self.assertIn("banda_salarial", antes["faltantes"])
        respuesta = cliente.post(url, {
            "convocatoria_id": convocatoria.pk, "beneficios": "Capacitación", "vacantes": 4,
        }, format="json")
        self.assertEqual(respuesta.status_code, 200)
        despues = respuesta.json()["data"]
        self.assertGreater(despues["transparencia_pct"], antes["transparencia_pct"])
        self.assertNotIn("banda_salarial", despues["faltantes"])
        criterios = {item["criterio"]: item["presente"] for item in despues["desglose_transparencia"]}
        self.assertTrue(criterios["beneficios"])
        self.assertFalse(criterios["banda_salarial"])
        convocatoria.refresh_from_db()
        self.assertEqual(convocatoria.estado, ESTADO_PUBLICADA)
        self.assertEqual(convocatoria.beneficios, "")
        self.assertEqual(Convocatoria.objects.count(), 1)
        self.assertFalse(Notificacion.objects.exists())
        self.assertFalse(InteraccionConvocatoria.objects.exists())
        self.assertEqual(cliente.post(url, {"estado": "publicada"}, format="json").status_code, 400)
        self.assertEqual(self.cliente(self.talento).post(url, {}, format="json").status_code, 403)
        Convocatoria.objects.filter(pk=convocatoria.pk).update(estado=ESTADO_CADUCADA)
        self.assertEqual(cliente.post(url, {"convocatoria_id": convocatoria.pk}, format="json").status_code, 409)
        Convocatoria.objects.filter(pk=convocatoria.pk).update(empresa_id=self.otra.pk)
        self.assertEqual(cliente.post(url, {"convocatoria_id": convocatoria.pk}, format="json").status_code, 404)

    def test_afinidad_de_referencias_caducadas_sin_modificar_interacciones(self):
        convocatoria = self.publicada()
        Convocatoria.objects.filter(pk=convocatoria.pk).update(estado=ESTADO_CADUCADA)
        for tipo in ("guardada", "vista"):
            InteraccionConvocatoria.objects.create(usuario=self.talento, convocatoria=convocatoria, tipo=tipo)
        antes = list(InteraccionConvocatoria.objects.values())
        cliente = self.cliente(self.talento)
        self.assertFalse(cliente.get(reverse("api_v1:matching-feed")).json()["data"]["items"])
        for lista in ("guardadas", "historial"):
            ficha, = cliente.get(reverse("api_v1:" + lista)).json()["data"]
            self.assertEqual(ficha["id"], convocatoria.pk)
            self.assertIsInstance(ficha["match"], int)
            self.assertIsInstance(ficha["chips"], list)
            self.assertTrue(ficha["guardada"])
            self.assertNotIn("banda_salarial_min", ficha)
        self.assertEqual(list(InteraccionConvocatoria.objects.values()), antes)
        detalle = reverse("api_v1:convocatoria", args=[convocatoria.pk])
        self.assertEqual(cliente.get(detalle).status_code, 200)
        tercero = get_user_model().objects.create_user("sin_referencia")
        self.assertEqual(self.cliente(tercero).get(detalle).status_code, 404)
