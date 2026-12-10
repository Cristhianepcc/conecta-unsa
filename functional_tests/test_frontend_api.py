"""Recorridos del frontend contra Django y PostgreSQL, con traza HTTP saneada."""

import json
import os
from datetime import timedelta
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from secrets import token_urlsafe
from shutil import copytree, ignore_patterns
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch
from urllib.parse import urlsplit

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.utils import timezone
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import AccessToken
from selenium import webdriver
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.ui import WebDriverWait

from apps.convocatorias.models import Convocatoria
from apps.core.models import AdminAllowlist
from apps.empresas.models import Empresa, Reclutador
from apps.notificaciones.models import Notificacion
from apps.taxonomia.models import Carrera
from conecta_unsa.api.test_autenticacion import sesion_social


class FrontendMountTests(TestCase):
    @override_settings(
        CORS_ALLOWED_ORIGINS=["http://127.0.0.1:5173"],
        FRONTEND_URL="http://127.0.0.1:5173/",
    )
    def test_shell_y_cors_explicito(self):
        shell = self.client.get("/app/")
        self.assertEqual(shell.status_code, 200)
        self.assertIn(b"./app.js", b"".join(shell.streaming_content))
        self.assertIn("no-store", shell.headers["Cache-Control"])
        self.assertEqual(self.client.get("/app/README.md").status_code, 404)
        puente = self.client.get("/frontend/continuar/")
        self.assertEqual(puente.url, "http://127.0.0.1:5173/#/google")
        for origen in ("http://127.0.0.1:5173", "https://otro.example.invalid"):
            with self.subTest(origen=origen):
                respuesta = self.client.options(
                    "/api/v1/auth/institucional/",
                    HTTP_ORIGIN=origen,
                    HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
                    HTTP_ACCESS_CONTROL_REQUEST_HEADERS="content-type,x-csrftoken",
                )
                self.assertEqual(respuesta.headers.get("Access-Control-Allow-Origin"),
                                 origen if origen == "http://127.0.0.1:5173" else None)

    def test_cierre_del_puente_requiere_csrf_y_limpia_sesion_django(self):
        cliente = Client(enforce_csrf_checks=True)
        usuario = get_user_model().objects.create_user("usuario_sesion")
        cliente.force_login(usuario)
        self.assertEqual(cliente.post("/frontend/seguridad/").status_code, 403)
        csrf = cliente.get("/frontend/seguridad/").json()["data"]["csrf"]
        self.assertEqual(cliente.post("/frontend/seguridad/", HTTP_X_CSRFTOKEN=csrf).status_code, 204)
        self.assertNotIn("_auth_user_id", cliente.session)


class FrontendSeleniumTests(StaticLiveServerTestCase):
    def setUp(self):
        opciones = Options()
        opciones.add_argument("--headless")
        opciones.add_argument("--no-sandbox")
        opciones.add_argument("--disable-dev-shm-usage")
        opciones.add_argument("--window-size=1360,950")
        opciones.add_argument("--lang=es-PE")
        opciones.set_capability("goog:loggingPrefs", {"performance": "ALL"})
        self.driver = webdriver.Chrome(options=opciones)
        self.addCleanup(self.driver.quit)
        self.wait = WebDriverWait(self.driver, 12, ignored_exceptions=(StaleElementReferenceException,))
        self.clave = token_urlsafe(24)
        call_command("seed_config", verbosity=0)
        call_command("seed_taxonomia", verbosity=0)
        call_command("seed_elegibilidad", verbosity=0)
        self.carrera = Carrera.objects.get(nombre="Ingeniería Industrial")
        self.evidencias = os.getenv("FRONTEND_EVIDENCIAS")

    def pantalla(self, titulo):
        def coincide(driver):
            return any(titulo in nodo.text for nodo in driver.find_elements(By.TAG_NAME, "h1"))
        self.wait.until(coincide, f"Pantalla esperada: {titulo}")

    def texto(self, texto, selector="main"):
        self.wait.until(lambda driver: texto in driver.find_element(By.CSS_SELECTOR, selector).text,
                        f"Texto esperado: {texto}")

    def enlace(self, texto):
        self.wait.until(lambda driver: driver.find_element(By.LINK_TEXT, texto)).click()

    def boton(self, texto):
        def por_texto(driver):
            return next((n for n in driver.find_elements(By.TAG_NAME, "button")
                         if n.text == texto and n.is_enabled()), False)
        self.wait.until(por_texto).click()

    def llenar(self, datos):
        for nombre, valor in datos.items():
            campo = self.driver.find_element(By.NAME, nombre)
            if campo.tag_name == "select":
                Select(campo).select_by_value(str(valor))
            elif campo.get_attribute("type") == "checkbox":
                if campo.is_selected() != valor:
                    campo.click()
            elif campo.get_attribute("type") == "date":
                self.driver.execute_script("arguments[0].value = arguments[1]", campo, valor)
            else:
                campo.clear()
                campo.send_keys(valor)

    def abrir(self, ruta=""):
        self.driver.get(self.live_server_url + "/app/#/" + ruta)

    def iniciar_google(self, usuario):
        self.abrir()
        self.pantalla("Encuentra tu oportunidad ideal")
        sesion, _ = sesion_social(usuario)
        for nombre, valor in sesion.cookies.items():
            self.driver.add_cookie({"name": nombre, "value": valor.value, "path": "/"})
        self.abrir("google")

    def api_usada(self, *esperadas):
        peticiones = []
        for fila in self.driver.get_log("performance"):
            mensaje = json.loads(fila["message"])["message"]
            if mensaje["method"] != "Network.requestWillBeSent":
                continue
            peticion = mensaje["params"]["request"]
            url = urlsplit(peticion["url"])
            if url.netloc == urlsplit(self.live_server_url).netloc:
                peticiones.append((peticion["method"], url.path))
        self.assertTrue(set(esperadas).issubset(peticiones), f"Se observaron {peticiones}")
        prefijos = ("/api/v1/", "/app/", "/static/", "/frontend/seguridad/")
        ajenas = [(metodo, ruta) for metodo, ruta in peticiones
                  if ruta not in ("/favicon.ico",) and not ruta.startswith(prefijos)]
        self.assertEqual(ajenas, [], "El recorrido debe utilizar las rutas REST para los datos.")
        if self.evidencias:
            carpeta = Path(self.evidencias)
            carpeta.mkdir(parents=True, exist_ok=True)
            (carpeta / (self._testMethodName + ".json")).write_text(
                json.dumps([{"metodo": m, "ruta": r} for m, r in peticiones if r.startswith("/api/v1/")],
                           ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
            )
        return peticiones

    def captura(self, nombre):
        if self.evidencias:
            carpeta = Path(self.evidencias)
            carpeta.mkdir(parents=True, exist_ok=True)
            self.driver.save_screenshot(str(carpeta / (nombre + ".png")))

    def empresa(self):
        cuenta = get_user_model().objects.create_user("empresa_navegador", password=self.clave)
        cuenta.perfil.rol = "reclutador"
        cuenta.perfil.save(update_fields=["rol"])
        empresa = Empresa.objects.create(
            ruc="20900000042", razon_social="Empresa de Demostración", estado="activa",
        )
        Reclutador.objects.create(usuario=cuenta, empresa=empresa, nombres="Equipo", ap_paterno="Demo")
        return cuenta, empresa

    def ingresar_empresa(self, usuario, antes_de_enviar=None):
        self.abrir("login")
        self.pantalla("Iniciar sesión")
        self.llenar({"username": usuario, "password": self.clave})
        if antes_de_enviar:
            antes_de_enviar()
        self.boton("Ingresar como empresa")
        self.pantalla("Panel de empresa")

    def datos_publicacion(self):
        return {
            "tipo": "empleo", "titulo": "Analista de ingeniería de demostración",
            "descripcion": "Oportunidad sintética para revisar indicadores y procedimientos en un equipo de ingeniería.",
            "modalidad": "hibrido", "ubicacion": "Arequipa", "duracion_estimada": "6 meses",
            "fecha_limite": (timezone.localdate() + timedelta(days=30)).isoformat(),
            "medio_postulacion": "https://example.invalid/postular", "email_contacto": "empleo@example.invalid",
            "no_discriminacion": True, "regimen": "Sector privado", "carreras_objetivo": self.carrera.pk,
        }

    def convocatoria(self, empresa, estado="publicada"):
        datos = self.datos_publicacion()
        datos.pop("carreras_objetivo")
        ficha = Convocatoria.objects.create(empresa_id=empresa.pk, estado=estado, **datos)
        ficha.reemplazar_carreras_objetivo((self.carrera.pk,))
        return ficha

    def test_egresado_perfil_feed_guardadas_historial_y_avisos(self):
        _, empresa = self.empresa()
        ficha = self.convocatoria(empresa)
        persona = get_user_model().objects.create_user("talento_demo", email="talento.navegador@unsa.edu.pe")
        aviso = Notificacion.objects.create(usuario=persona, mensaje="Oportunidad de demostración disponible")
        self.iniciar_google(persona)
        self.pantalla("Completar perfil")
        self.llenar({"dni": "01010108"})
        self.boton("Validar DNI")
        self.texto("El padrón no encontró coincidencias.")
        self.llenar({"carrera_id": self.carrera.pk, "estado_academico": "egresado", "consentimiento_datos": True,
                     "consentimiento_matching": True, "consentimiento_credencial_publica": True})
        self.boton("Completar perfil")
        self.pantalla("Mi perfil")
        self.llenar({"frecuencia": "semanal"})
        self.boton("Guardar preferencias")
        self.texto("Preferencias guardadas.")
        self.llenar({"tipo": "idioma", "detalle": "Idioma de ejemplo", "visible_para_empresas": True})
        self.boton("Agregar credencial")
        self.texto("Idioma de ejemplo")
        self.enlace("Abrir mi credencial")
        self.texto("Idioma de ejemplo")
        self.abrir("perfil")
        self.pantalla("Mi perfil")
        self.boton("Eliminar")
        self.wait.until(lambda driver: "Idioma de ejemplo" not in driver.find_element(By.TAG_NAME, "main").text)
        self.abrir("feed")
        self.pantalla("Oportunidades para ti")
        self.texto(ficha.titulo)
        Select(self.driver.find_element(By.ID, "tipo-feed")).select_by_value("empleo")
        Select(self.driver.find_element(By.ID, "orden")).select_by_value("reciente")
        self.boton("Aplicar filtros")
        self.texto(ficha.titulo)
        self.captura("frontend-feed")
        self.enlace("Ver convocatoria")
        self.pantalla(ficha.titulo)
        self.boton("Guardar")
        self.texto("Quitar guardado")
        self.boton("Preparar postulación")
        self.texto("Abrir el medio de postulación")
        self.enlace("Guardadas")
        self.pantalla("Convocatorias guardadas")
        self.texto(ficha.titulo)
        self.enlace("Historial")
        self.pantalla("Historial de visitas")
        self.texto(ficha.titulo)
        self.enlace("Notificaciones")
        self.pantalla("Notificaciones")
        self.texto("1 sin leer")
        aviso.refresh_from_db()
        self.assertFalse(aviso.leido)
        self.boton("Marcar como leída")
        self.texto("0 sin leer")
        aviso.refresh_from_db()
        self.assertTrue(aviso.leido)
        self.enlace("Comunicados")
        self.pantalla("Mensajes institucionales")
        self.boton("Cerrar sesión")
        self.pantalla("Iniciar sesión")
        self.api_usada(
            ("POST", "/api/v1/auth/institucional/"), ("GET", "/api/v1/taxonomia/"),
            ("GET", "/api/v1/integraciones/validar-dni/"),
            ("PUT", "/api/v1/usuarios/me/perfil/"), ("PATCH", "/api/v1/usuarios/me/preferencias/"),
            ("POST", "/api/v1/usuarios/me/credenciales/"),
            ("GET", "/api/v1/matching/feed/"), ("GET", f"/api/v1/convocatorias/{ficha.pk}/"),
            ("PUT", f"/api/v1/convocatorias/{ficha.pk}/guardado/"),
            ("POST", f"/api/v1/convocatorias/{ficha.pk}/postulacion/"),
            ("GET", "/api/v1/convocatorias/guardadas/"), ("GET", "/api/v1/convocatorias/historial/"),
            ("GET", "/api/v1/notificaciones/"), ("PATCH", "/api/v1/notificaciones/lectura/"),
            ("POST", "/api/v1/auth/logout/"),
        )

    def test_empresa_ingresa_edita_su_perfil_publica_y_corrige(self):
        cuenta, empresa = self.empresa()
        self.abrir()
        self.pantalla("Encuentra tu oportunidad ideal")
        self.captura("frontend-portada")
        self.ingresar_empresa(cuenta.username)
        self.captura("frontend-empresa")
        self.enlace("Editar perfil de empresa")
        self.pantalla("Perfil de empresa")
        self.llenar({"nombre_comercial": "Empresa Demo Actualizada"})
        self.boton("Actualizar perfil de empresa")
        self.pantalla("Perfil de empresa")
        self.wait.until(lambda _: Empresa.objects.get(pk=empresa.pk).nombre_comercial == "Empresa Demo Actualizada")
        self.enlace("Dashboard")
        self.enlace("Publicar convocatoria")
        self.pantalla("Publicar convocatoria")
        datos = self.datos_publicacion()
        self.llenar(datos)
        self.boton("Enviar convocatoria")
        self.pantalla("Convocatoria enviada")
        ficha = Convocatoria.objects.get(titulo=datos["titulo"])
        self.enlace("Volver al panel")
        self.enlace("Editar")
        self.pantalla("Editar convocatoria")
        self.llenar({"titulo": "Convocatoria corregida en navegador"})
        self.boton("Actualizar y reenviar")
        self.pantalla("Convocatoria actualizada")
        ficha.refresh_from_db()
        self.assertEqual(ficha.titulo, "Convocatoria corregida en navegador")
        self.api_usada(
            ("GET", "/api/v1/inicio/"), ("POST", "/api/v1/auth/empresa/"),
            ("GET", "/api/v1/empresas/me/dashboard/"), ("PATCH", "/api/v1/empresas/me/"),
            ("POST", "/api/v1/convocatorias/"), ("PATCH", f"/api/v1/convocatorias/{ficha.pk}/"),
        )

    def test_registro_y_dashboard_pendiente(self):
        self.abrir("registro")
        self.pantalla("Registrar empresa")
        self.llenar({
            "empresa.ruc": "20900000045", "empresa.razon_social": "Empresa Pendiente Demo",
            "reclutador.username": "registro_demo", "reclutador.password1": self.clave,
            "reclutador.password2": self.clave, "reclutador.nombres": "Equipo", "reclutador.ap_paterno": "Demo",
        })
        self.boton("Registrar empresa")
        self.pantalla("Empresa registrada")
        self.ingresar_empresa("registro_demo")
        self.texto("La empresa tiene estado pendiente")
        self.assertFalse(self.driver.find_elements(By.LINK_TEXT, "Publicar convocatoria"))
        self.api_usada(("POST", "/api/v1/empresas/"), ("POST", "/api/v1/auth/empresa/"),
                       ("GET", "/api/v1/empresas/me/dashboard/"))

    def test_shell_independiente_consume_api_y_canjea_sesion_en_otro_puerto(self):
        usuario = get_user_model().objects.create_user("talento_origen", email="origen.navegador@unsa.edu.pe")
        sesion, _ = sesion_social(usuario)
        with TemporaryDirectory() as carpeta:
            estatico = Path(carpeta) / "frontend"
            copytree(settings.BASE_DIR / "frontend", estatico, ignore=ignore_patterns("README.md"))
            (estatico / "config.js").write_text(
                f'export const API_BASE = "{self.live_server_url}/api/v1/";\n', encoding="utf-8",
            )
            manejador = partial(SimpleHTTPRequestHandler, directory=estatico)
            with ThreadingHTTPServer((self.host, 0), manejador) as servidor:
                hilo = Thread(target=servidor.serve_forever, daemon=True)
                hilo.start()
                origen = f"http://{self.host}:{servidor.server_port}"
                try:
                    with override_settings(CORS_ALLOWED_ORIGINS=[origen], CSRF_TRUSTED_ORIGINS=[origen],
                                           FRONTEND_URL=origen + "/"):
                        self.driver.get(self.live_server_url + "/app/")
                        self.pantalla("Encuentra tu oportunidad ideal")
                        for nombre, valor in sesion.cookies.items():
                            self.driver.add_cookie({"name": nombre, "value": valor.value, "path": "/"})
                        self.driver.get(origen)
                        self.pantalla("Encuentra tu oportunidad ideal")
                        self.driver.get(origen + "/#/google")
                        self.pantalla("Completar perfil")
                        self.assertTrue(self.driver.current_url.startswith(origen))
                        self.api_usada(("GET", "/api/v1/inicio/"), ("POST", "/api/v1/auth/institucional/"),
                                       ("GET", "/api/v1/usuarios/me/perfil/"))
                finally:
                    servidor.shutdown()
                    hilo.join()

    def test_moderacion_consulta_y_observa_con_notificacion(self):
        reclutador, empresa = self.empresa()
        ficha = self.convocatoria(empresa, "pendiente")
        administrador = get_user_model().objects.create_user("moderador_demo", email="admin.navegador@unsa.edu.pe")
        AdminAllowlist.objects.create(email=administrador.email)
        self.iniciar_google(administrador)
        self.pantalla("Bandeja de revisión")
        self.texto(ficha.titulo)
        self.captura("frontend-moderacion")
        self.enlace("Revisar")
        self.pantalla("Revisar convocatoria")
        self.llenar({"accion": "observar", "comentario": "Completa la información de los requisitos."})
        self.boton("Guardar decisión")
        self.pantalla("Revisión guardada")
        ficha.refresh_from_db()
        self.assertEqual(ficha.estado, "observada")
        self.assertTrue(Notificacion.objects.filter(usuario=reclutador).exists())
        empresa_lote = Empresa.objects.create(ruc="20900000048", razon_social="Empresa de aprobación masiva")
        otra = self.convocatoria(empresa_lote, "pendiente")
        otra.titulo = "Convocatoria distinta para aprobación en lote"
        otra.transparencia_pct = 82
        otra.save(update_fields=["titulo", "transparencia_pct"])
        self.enlace("Volver a la bandeja")
        self.pantalla("Bandeja de revisión")
        self.texto(otra.titulo)
        casilla = self.driver.find_element(By.ID, f"aprobar-{otra.pk}")
        self.assertTrue(casilla.is_enabled())
        casilla.click()
        self.boton("Aprobar selección")
        self.texto("1 aprobadas y 0 omitidas.")
        otra.refresh_from_db()
        self.assertEqual(otra.estado, "publicada")
        self.api_usada(("GET", "/api/v1/admin/convocatorias/"),
                       ("GET", f"/api/v1/admin/convocatorias/{ficha.pk}/"),
                       ("POST", f"/api/v1/admin/convocatorias/{ficha.pk}/revision/"),
                       ("POST", "/api/v1/admin/convocatorias/aprobacion-lote/"))

    def test_renovacion_y_sesion_revocada(self):
        cuenta, _ = self.empresa()
        with patch.object(AccessToken, "lifetime", timedelta(seconds=2)):
            self.ingresar_empresa(cuenta.username)
        inicial = OutstandingToken.objects.get(user=cuenta)
        self.wait.until(lambda _: timezone.now() >= inicial.created_at + timedelta(seconds=2))
        self.abrir("empresa/perfil")
        self.pantalla("Perfil de empresa")
        self.assertTrue(BlacklistedToken.objects.filter(token=inicial).exists())
        nuevo = OutstandingToken.objects.filter(user=cuenta).exclude(pk=inicial.pk).get()
        BlacklistedToken.objects.get_or_create(token=nuevo)
        # La rotación deja un access válido. Un nuevo login con access breve permite probar
        # de forma determinista la respuesta del cliente ante un refresh revocado.
        self.boton("Cerrar sesión")
        self.pantalla("Iniciar sesión")
        with patch.object(AccessToken, "lifetime", timedelta(seconds=2)):
            self.ingresar_empresa(cuenta.username)
        vigente = OutstandingToken.objects.filter(user=cuenta).latest("pk")
        BlacklistedToken.objects.get_or_create(token=vigente)
        self.wait.until(lambda _: timezone.now() >= vigente.created_at + timedelta(seconds=2))
        self.abrir("empresa/perfil")
        self.pantalla("Iniciar sesión")
        self.texto("La sesión ha vencido.")
        peticiones = self.api_usada(("POST", "/api/v1/auth/refresh/"),
                                    ("GET", "/api/v1/empresas/me/"), ("POST", "/api/v1/auth/logout/"))
        self.assertEqual(peticiones.count(("POST", "/api/v1/auth/refresh/")), 2)
