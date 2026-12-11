from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

from allauth.account.models import EmailAddress
from allauth.account.utils import perform_login
from allauth.core import context
from allauth.socialaccount.models import SocialAccount, SocialLogin
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.contrib.messages.storage.fallback import FallbackStorage
from django.contrib.sessions.backends.db import SessionStore
from django.db import close_old_connections, connections
from django.middleware.csrf import get_token
from django.test import Client, RequestFactory, TestCase, TransactionTestCase, override_settings
from django.urls import reverse

from apps.core.models import AdminAllowlist
from apps.empresas.models import Empresa, Reclutador
from apps.usuarios.aplicacion.demo import CUENTAS_DEMO
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken


USUARIO = get_user_model()
CLAVE = "Clave-local-de-pruebas-82"


def sesion_social(usuario, *, proveedor="google", dominio="unsa.edu.pe", verificado=True, cliente=None):
    cliente = cliente or Client(enforce_csrf_checks=True)
    direccion, _ = EmailAddress.objects.update_or_create(
        user=usuario, email=usuario.email, defaults={"verified": verificado, "primary": True},
    )
    cuenta = SocialAccount.objects.create(
        user=usuario, provider=proveedor, uid=f"workspace-fixture-{usuario.pk}", extra_data={"hd": dominio},
    )
    solicitud = RequestFactory().get("/accounts/google/login/callback/")
    solicitud.user = AnonymousUser()
    solicitud.session = SessionStore()
    solicitud._messages = FallbackStorage(solicitud)
    datos_google = SocialLogin(user=usuario, account=cuenta, email_addresses=[direccion])
    with context.request_context(solicitud):
        perform_login(solicitud, usuario, email_verification="none", signal_kwargs={"sociallogin": datos_google})
    csrf = get_token(solicitud)
    solicitud.session.save()
    cliente.cookies[settings.SESSION_COOKIE_NAME] = solicitud.session.session_key
    cliente.cookies[settings.CSRF_COOKIE_NAME] = solicitud.META["CSRF_COOKIE"]
    return cliente, csrf


class AutenticacionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.empresa = Empresa.objects.create(ruc="20123456780", razon_social="Empresa sintética")
        cls.usuario = USUARIO.objects.create_user("reclutador_prueba", password=CLAVE)
        cls.usuario.perfil.rol = "reclutador"
        cls.usuario.perfil.save()
        Reclutador.objects.create(usuario=cls.usuario, empresa=cls.empresa)
        cls.egresado = USUARIO.objects.create_user(
            "talento_prueba", email="talento.prueba@unsa.edu.pe", password=CLAVE,
        )

    def post(self, nombre, data, **kwargs):
        return self.client.post(reverse(f"api_v1:{nombre}"), data, content_type="application/json", **kwargs)

    def test_empresa_pendiente_accede_y_me_no_devuelve_datos_privados(self):
        respuesta = self.post("auth-empresa", {"username": self.usuario.username, "password": CLAVE})
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("no-store", respuesta.headers["Cache-Control"])
        data = respuesta.json()["data"]
        self.assertEqual(
            data["cuenta"], {"id": self.usuario.pk, "rol": "reclutador",
                             "perfil_completo": False, "destino": "dashboard-empresa",
                             "nombre_visible": self.usuario.username},
        )
        me = self.client.get(reverse("api_v1:usuarios-me"), HTTP_AUTHORIZATION=f"Bearer {data['access']}")
        self.assertEqual(me.json()["data"], data["cuenta"])

    def test_login_incorrecto_rol_ajeno_y_campos_no_permitidos(self):
        url = "auth-empresa"
        respuesta = self.post(url, {"username": self.usuario.username, "password": "incorrecta"})
        self.assertEqual((respuesta.status_code, respuesta.json()["error"]["codigo"]), (401, "credenciales_invalidas"))
        self.assertEqual(self.post(url, {"username": self.egresado.username, "password": CLAVE}).status_code, 403)
        self.assertIn("rol", self.post(url, {"rol": "admin"}).json()["error"]["campos"])

    def test_sesion_local_no_ejecuta_canje_institucional(self):
        self.client.force_login(self.egresado)
        respuesta = self.post("auth-institucional", {})
        self.assertEqual((respuesta.status_code, respuesta.json()["error"]["codigo"]), (401, "no_autenticado"))

    def test_canje_google_verificado_y_csrf(self):
        cliente, csrf = sesion_social(self.egresado)
        url = reverse("api_v1:auth-institucional")
        self.assertEqual(cliente.post(url, {}, content_type="application/json").status_code, 403)
        r = cliente.post(url, {}, content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["data"]["cuenta"]["rol"], "egresado")

    def test_google_sin_workspace_no_da_procedencia(self):
        cliente, csrf = sesion_social(self.egresado, dominio="")
        url = reverse("api_v1:auth-institucional")
        self.assertEqual(cliente.post(url, {}, content_type="application/json", HTTP_X_CSRFTOKEN=csrf).status_code, 401)

    def test_allowlist_vigente_se_evalua_con_access_ya_emitido(self):
        AdminAllowlist.objects.create(email=self.egresado.email)
        jwt = str(RefreshToken.for_user(self.egresado).access_token)
        url = reverse("api_v1:usuarios-me")
        headers = {"HTTP_AUTHORIZATION": f"Bearer {jwt}"}
        self.assertEqual(self.client.get(url, **headers).json()["data"]["rol"], "admin")
        AdminAllowlist.objects.filter(email=self.egresado.email).delete()
        self.assertEqual(self.client.get(url, **headers).json()["data"]["rol"], "egresado")

    def test_refresh_rotado_logout_idempotente_y_token_vencido(self):
        refresh = str(RefreshToken.for_user(self.usuario))
        renovado = self.post("auth-refresh", {"refresh": refresh}).json()["data"]["refresh"]
        self.assertNotEqual(refresh, renovado)
        rechazado = self.post("auth-refresh", {"refresh": refresh})
        self.assertEqual((rechazado.status_code, rechazado.json()["error"]["codigo"]), (401, "refresh_invalido"))
        self.assertEqual(self.post("auth-logout", {"refresh": renovado}).content, b"")
        self.assertEqual(self.post("auth-logout", {"refresh": renovado}).status_code, 204)
        self.assertEqual(self.post("auth-refresh", {"refresh": renovado}).status_code, 401)
        jwt = AccessToken.for_user(self.usuario)
        jwt.set_exp(lifetime=timedelta(seconds=-1))
        resp = self.client.get(reverse("api_v1:usuarios-me"), HTTP_AUTHORIZATION=f"Bearer {jwt}")
        self.assertEqual((resp.status_code, resp.json()["error"]["codigo"]), (401, "no_autenticado"))


@override_settings(DEBUG=True, DEMO_MODE=True, FRONTEND_DEMO_LOGIN=True)
class AutenticacionDemoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        for rol, (username, correo) in CUENTAS_DEMO.items():
            USUARIO.objects.create_user(username, email=correo, password=CLAVE)
            if rol == "admin":
                AdminAllowlist.objects.create(email=correo)

    def ingresar(self, rol, password=CLAVE):
        return self.client.post(reverse("api_v1:auth-demo"), {"rol": rol, "password": password},
                                content_type="application/json")

    def test_usa_cuentas_sinteticas_existentes_por_rol_y_emite_solo_jwt(self):
        self.assertTrue(self.client.get(reverse("api_v1:inicio")).json()["data"]["demo_habilitada"])
        for rol in CUENTAS_DEMO:
            with self.subTest(rol=rol):
                respuesta = self.ingresar(rol)
                self.assertEqual(respuesta.status_code, 200)
                self.assertEqual(respuesta.json()["data"]["cuenta"]["rol"], rol)
                self.assertNotIn(settings.SESSION_COOKIE_NAME, respuesta.cookies)
        self.assertEqual(self.ingresar("admin", "incorrecta").status_code, 401)
        self.assertEqual(self.ingresar("reclutador").status_code, 400)
        AdminAllowlist.objects.all().delete()
        self.assertEqual(self.ingresar("admin").status_code, 401)

    def test_cada_bandera_desactiva_emision_uso_y_renovacion(self):
        tokens = self.ingresar("admin").json()["data"]
        for bandera in ("DEBUG", "DEMO_MODE", "FRONTEND_DEMO_LOGIN"):
            with self.subTest(bandera=bandera), override_settings(**{bandera: False}):
                self.assertFalse(self.client.get(reverse("api_v1:inicio")).json()["data"]["demo_habilitada"])
                self.assertEqual(self.ingresar("admin").status_code, 404)
                respuesta = self.client.get(reverse("api_v1:usuarios-me"),
                                            HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
                self.assertEqual(respuesta.status_code, 401)
                renovar = self.client.post(reverse("api_v1:auth-refresh"), {"refresh": tokens["refresh"]},
                                           content_type="application/json")
                self.assertEqual(renovar.status_code, 401)


class RotacionConcurrenteTests(TransactionTestCase):
    def test_solo_una_peticion_puede_rotar_el_mismo_refresh(self):
        usuario = USUARIO.objects.create_user("talento_rotacion")
        token = str(RefreshToken.for_user(usuario))
        url = reverse("api_v1:auth-refresh")
        inicio = Barrier(2)

        def peticion():
            close_old_connections()
            try:
                inicio.wait(timeout=10)
                return Client().post(url, {"refresh": token}, content_type="application/json").status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as ejecutor:
            self.assertCountEqual(ejecutor.map(lambda _: peticion(), range(2)), [200, 401])
