from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from rest_framework_simplejwt.tokens import RefreshToken

from apps.taxonomia.models import Carrera
from apps.usuarios.models import Credencial, PerfilTalento


class UsuariosRESTTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_taxonomia")
        cls.usuario = get_user_model().objects.create_user("perfil_api", first_name="Talento de prueba")
        cls.otro = get_user_model().objects.create_user("otra_identidad")
        cls.carrera = Carrera.objects.filter(activa=True).first()

    def setUp(self):
        self.acceso = str(RefreshToken.for_user(self.usuario).access_token)
        self.headers = {"HTTP_AUTHORIZATION": f"Bearer {self.acceso}"}

    def enviar(self, metodo, ruta, campos, **opciones):
        return getattr(self.client, metodo)(
            reverse(f"api_v1:{ruta}", **opciones), campos,
            content_type="application/json", **self.headers,
        )

    def test_perfil_vacio_y_alta_con_padrón(self):
        consulta = self.client.get(reverse("api_v1:perfil"), **self.headers)
        self.assertIsNone(consulta.json()["data"]["carrera_id"])
        self.assertFalse(PerfilTalento.objects.filter(usuario=self.usuario).exists())
        campos = {"dni": "12345678", "consentimiento_datos": True, "consentimiento_matching": True}
        resultado = self.enviar("put", "perfil", campos)
        self.assertEqual(resultado.status_code, 200)
        self.assertTrue(resultado.json()["data"]["identidad_verificada"])
        self.assertNotIn("dni", resultado.json()["data"])
        self.assertEqual(self.enviar("put", "perfil", campos).status_code, 409)

    def test_alta_invalida_no_deja_datos(self):
        campos = {"consentimiento_datos": False, "consentimiento_matching": True, "dni": "abc"}
        resultado = self.enviar("put", "perfil", campos)
        self.assertEqual(resultado.status_code, 400)
        self.assertFalse(PerfilTalento.objects.filter(usuario=self.usuario).exists())

    def test_preferencias_protegen_datos_verificados(self):
        PerfilTalento.objects.create(usuario=self.usuario, estado_academico="egresado", identidad_verificada=True)
        invalido = self.enviar("patch", "preferencias", {"estado_academico": "titulado"})
        self.assertEqual(invalido.status_code, 400)
        self.assertIn("estado_academico", invalido.json()["error"]["campos"])
        conflicto = self.enviar("patch", "preferencias", {
            "tipos_preferidos": ["empleo"], "categorias_silenciadas": ["empleo"],
        })
        self.assertEqual(conflicto.status_code, 400)
        valido = self.enviar("patch", "preferencias", {"carreras_extra": [self.carrera.pk], "frecuencia": "ninguna"})
        self.assertEqual(valido.json()["data"]["carreras_extra"], [self.carrera.pk])

    def test_credencial_publica_filtra_visibilidad_y_revoca(self):
        self.assertEqual(self.enviar("post", "credenciales", {"tipo": "taller", "fuente": "verificado"}).status_code, 400)
        visible = self.enviar("post", "credenciales", {
            "tipo": "taller", "detalle": "Taller público de prueba", "visible_para_empresas": True,
        })
        self.assertEqual(visible.status_code, 201)
        self.assertEqual(visible.json()["data"]["fuente"], "autodeclarado")
        self.enviar("post", "credenciales", {"tipo": "taller", "detalle": "Dato de uso privado"})
        activo = self.enviar("put", "visibilidad", {"activa": True}).json()["data"]
        url = reverse("api_v1:credencial-publica", kwargs={"slug": activo["slug"]})
        resultado = self.client.get(url)
        self.assertEqual(resultado.headers["X-Robots-Tag"], "noindex, nofollow")
        self.assertEqual([c["detalle"] for c in resultado.json()["data"]["credenciales"]], ["Taller público de prueba"])
        ficha = resultado.json()["data"]
        self.assertEqual(ficha["codigo"], activo["slug"].upper())
        self.assertIsInstance(ficha["credenciales"][0]["anio"], int)
        self.assertFalse(ficha["identidad_verificada"])
        self.assertIsNone(ficha["verificada_en"])
        self.assertRegex(ficha["emitida_en"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertFalse({"dni", "email", "usuario_id"} & ficha.keys())
        self.assertEqual(self.enviar("put", "visibilidad", {"activa": False}).json()["data"]["slug"], activo["slug"])
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_credencial_distingue_verificacion_historica_de_fecha_conocida(self):
        talento = PerfilTalento.objects.create(usuario=self.usuario, cred_slug="fecha-prueba", cred_activa=True,
                                               identidad_verificada=True)
        url = reverse("api_v1:credencial-publica", args=[talento.cred_slug])
        dato = self.client.get(url).json()["data"]
        self.assertTrue(dato["identidad_verificada"])
        self.assertIsNone(dato["verificada_en"])
        talento.registrar_identidad(True)
        talento.save()
        self.assertRegex(self.client.get(url).json()["data"]["verificada_en"], r"^\d{4}-\d{2}-\d{2}$")
        self.usuario.is_active = False
        self.usuario.save(update_fields=["is_active"])
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_solo_permite_borrar_una_credencial_autodeclarada_propia(self):
        propio = PerfilTalento.objects.create(usuario=self.usuario)
        ajeno = PerfilTalento.objects.create(usuario=self.otro)
        cred_ajena = Credencial.objects.create(perfil=ajeno, tipo="taller")
        cred_verificada = Credencial.objects.create(perfil=propio, tipo="idioma", fuente="verificado")
        cred_propia = Credencial.objects.create(perfil=propio, tipo="taller")
        for credencial, codigo in ((cred_ajena, 404), (cred_verificada, 403), (cred_propia, 204)):
            with self.subTest(codigo=codigo):
                resultado = self.client.delete(reverse("api_v1:credencial", args=[credencial.pk]), **self.headers)
                self.assertEqual(resultado.status_code, codigo)
