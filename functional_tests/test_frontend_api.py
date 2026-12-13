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
from django.core import mail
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
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.expected_conditions import staleness_of
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.ui import WebDriverWait

from apps.convocatorias.models import Convocatoria
from apps.core.models import AdminAllowlist
from apps.empresas.models import Empresa, Reclutador
from apps.notificaciones.models import Notificacion
from apps.taxonomia.models import Carrera
from conecta_unsa.api.test_autenticacion import sesion_social
from conecta_unsa.frontend import RECURSOS


class FrontendMountTests(TestCase):
    @override_settings(
        CORS_ALLOWED_ORIGINS=["http://127.0.0.1:5173"],
        FRONTEND_URL="http://127.0.0.1:5173/",
    )
    def test_shell_y_cors_explicito(self):
        shell = self.client.get("/")
        self.assertEqual(shell.status_code, 200)
        self.assertIn(b"./app.js", b"".join(shell.streaming_content))
        self.assertIn("no-store", shell.headers["Cache-Control"])
        self.assertEqual(self.client.get("/README.md").status_code, 404)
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

    @override_settings(FRONTEND_URL="/")
    def test_recursos_root_y_compatibilidad_solo_de_lectura(self):
        for ruta, destino in (
            ("/app/", "/"),
            ("/usuarios/credencial/compartida-42/", "/#/credenciales-publicas/compartida-42"),
            ("/convocatorias/42/", "/#/convocatorias/42"),
            ("/privacidad/", "/#/privacidad"),
        ):
            with self.subTest(ruta=ruta):
                self.assertRedirects(self.client.get(ruta), destino, fetch_redirect_response=False)
                self.assertEqual(self.client.post(ruta).status_code, 405)
        for ruta in ("/api/validar-dni/", "/usuarios/demo/admin/", "/convocatorias/42/guardar/"):
            self.assertEqual(self.client.get(ruta).status_code, 404)
        for recurso in RECURSOS:
            with self.subTest(recurso=recurso):
                respuesta = self.client.get("/" + recurso)
                self.assertEqual(respuesta.headers["Content-Type"], RECURSOS[recurso])
                self.assertTrue(b"".join(respuesta.streaming_content))
        self.assertEqual(self.client.get("/admin/login/").status_code, 200)

    @override_settings(FRONTEND_URL="/")
    def test_recuperacion_restablece_password_y_regresa_al_frontend(self):
        usuario = get_user_model().objects.create_user("recuperacion", email="recupera@example.invalid",
                                                       password="clave-anterior-pruebas")
        respuesta = self.client.post("/accounts/password/reset/", {"email": usuario.email})
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        enlace = next(palabra for palabra in mail.outbox[0].body.split()
                      if "/accounts/password/reset/key/" in palabra)
        formulario = self.client.get(urlsplit(enlace).path, follow=True)
        self.assertEqual(formulario.status_code, 200)
        nueva = token_urlsafe(24)
        destino = formulario.redirect_chain[-1][0]
        confirmado = self.client.post(destino, {"password1": nueva, "password2": nueva}, follow=True)
        self.assertContains(confirmado, "Volver a Conecta UNSA")
        usuario.refresh_from_db()
        self.assertTrue(usuario.check_password(nueva))
        self.assertRedirects(self.client.get("/frontend/acceso/"), "/#/login", fetch_redirect_response=False)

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
        def hacer_clic(driver):
            if driver.find_elements(By.CSS_SELECTOR, "#aplicacion[aria-busy=true]"):
                return False
            enlace = next((n for n in driver.find_elements(By.LINK_TEXT, texto) if n.is_displayed()), None)
            if enlace is None:
                return False
            # La barra sticky puede cubrir un enlace al que Chrome desplaza al borde.
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'})", enlace)
            enlace.click()
            return True
        self.wait.until(hacer_clic)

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
        self.driver.get(self.live_server_url + "/#/" + ruta)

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
        prefijos = ("/api/v1/", "/static/", "/frontend/seguridad/")
        ajenas = [(metodo, ruta) for metodo, ruta in peticiones
                  if ruta not in ("/", "/favicon.ico")
                  and ruta.removeprefix("/") not in RECURSOS and not ruta.startswith(prefijos)]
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

    def ingresar_empresa(self, usuario, antes_de_enviar=None, *, origen=None):
        if origen:
            self.driver.get(origen + "/#/login")
        else:
            self.abrir("login")
        self.pantalla("Iniciar sesión")
        self.boton("Soy empresa")
        self.wait.until(lambda d: d.find_element(By.NAME, "username").is_displayed())
        self.llenar({"username": usuario, "password": self.clave})
        if antes_de_enviar:
            antes_de_enviar()
        self.driver.find_element(By.CSS_SELECTOR, "form[data-accion=login-empresa] button[type=submit]").click()
        self.pantalla("Mis convocatorias")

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
        self.pantalla("Completa tu perfil")
        self.wait.until(lambda d: d.find_element(By.CSS_SELECTOR, "dialog[open]"))
        self.llenar({"consentimiento_datos": True, "consentimiento_matching": True,
                     "consentimiento_credencial_publica": True})
        self.boton("Acepto y continuar")
        self.llenar({"dni": "01010108"})
        self.texto("DNI no encontrado en el padrón")
        self.llenar({"carrera_id": self.carrera.pk, "estado_academico": "egresado"})
        self.boton("Activar mi perfil")
        self.pantalla("Mi perfil")
        self.llenar({"frecuencia": "semanal"})
        self.boton("Guardar preferencias")
        self.texto("Preferencias guardadas.")
        self.llenar({"tipo": "idioma", "detalle": "Idioma de ejemplo", "visible_para_empresas": True})
        self.boton("Agregar")
        self.texto("Idioma de ejemplo")
        self.abrir("credencial")
        self.pantalla("Credencial pública")
        enlace_credencial = self.driver.find_element(By.CSS_SELECTOR, "a[href*=credenciales-publicas]")
        self.driver.get(enlace_credencial.get_attribute("href"))
        self.texto("Idioma de ejemplo")
        self.abrir("perfil")
        self.pantalla("Mi perfil")
        self.driver.find_element(By.CSS_SELECTOR, "form[data-accion=eliminar-credencial] button").click()
        self.wait.until(lambda driver: "Idioma de ejemplo" not in driver.find_element(By.TAG_NAME, "main").text)
        self.abrir("feed")
        self.pantalla("Panel del egresado")
        self.texto(ficha.titulo)
        orden_previo = self.driver.find_element(By.ID, "orden-convocatorias")
        self.driver.find_element(By.CSS_SELECTOR, "a[href*='tipo=empleo']").click()
        self.wait.until(lambda d: "tipo=empleo" in d.current_url)
        self.wait.until(staleness_of(orden_previo))
        self.wait.until(lambda d: not d.find_elements(By.CSS_SELECTOR, "#aplicacion[aria-busy=true]"))
        orden = self.driver.find_element(By.ID, "orden-convocatorias")
        Select(orden).select_by_value("reciente")
        self.wait.until(lambda d: "orden=reciente" in d.current_url)
        self.texto(ficha.titulo)
        self.captura("frontend-feed")
        self.enlace("Ver oportunidad")
        self.pantalla(ficha.titulo)
        self.boton("Guardar")
        self.texto("Guardada")
        self.enlace("Postular ahora")
        self.texto("Abrir el medio de postulación")
        self.enlace("Guardadas")
        self.pantalla("Convocatorias guardadas")
        self.texto(ficha.titulo)
        self.enlace("Historial")
        self.pantalla("Historial de vistas")
        self.texto(ficha.titulo)
        self.enlace("Notificaciones")
        self.pantalla("Notificaciones")
        self.texto("1 sin leer")
        aviso.refresh_from_db()
        self.assertFalse(aviso.leido)
        self.boton("Marcar como leída")
        self.texto("Todo al día")
        aviso.refresh_from_db()
        self.assertTrue(aviso.leido)
        self.enlace("Mensajes")
        self.pantalla("Mensajes institucionales")
        self.enlace("Cerrar sesión")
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
        self.enlace("Perfil de empresa")
        self.pantalla("Perfil de empresa")
        self.llenar({"nombre_comercial": "Empresa Demo Actualizada"})
        self.boton("Guardar cambios")
        self.pantalla("Perfil de empresa")
        self.wait.until(lambda _: Empresa.objects.get(pk=empresa.pk).nombre_comercial == "Empresa Demo Actualizada")
        self.enlace("Inicio")
        self.enlace("Publicar convocatoria")
        self.pantalla("Publicar convocatoria")
        puntaje = (By.CSS_SELECTOR, "[data-puntaje]")
        self.wait.until(lambda d: d.find_element(*puntaje).text == "0%")
        datos = self.datos_publicacion()
        carrera = datos.pop("carreras_objetivo")
        datos["salario_confidencial"] = True
        self.llenar(datos)
        self.wait.until(lambda d: d.find_element(*puntaje).text not in ("—", "0%", ""))
        self.assertFalse(Convocatoria.objects.filter(empresa_id=empresa.pk).exists())
        casilla = self.driver.find_element(By.CSS_SELECTOR, f"input[name=carreras_objetivo][value='{carrera}']")
        casilla.send_keys(Keys.SPACE)
        self.assertTrue(casilla.is_selected())
        self.driver.find_element(By.CSS_SELECTOR, "form[data-accion=guardar-convocatoria] button[type=submit]").click()
        self.texto("Convocatoria enviada")
        ficha = Convocatoria.objects.get(titulo=datos["titulo"])
        self.enlace("Volver al panel")
        self.enlace("Editar")
        self.pantalla("Editar convocatoria")
        for campo in ("email_contacto", "medio_postulacion"):
            self.assertEqual(self.driver.find_element(By.NAME, campo).get_attribute("value"), datos[campo])
        self.llenar({"titulo": "Convocatoria corregida en navegador"})
        self.boton("Guardar y reenviar")
        self.texto("Convocatoria actualizada")
        ficha.refresh_from_db()
        self.assertEqual(ficha.titulo, "Convocatoria corregida en navegador")
        self.api_usada(
            ("GET", "/api/v1/inicio/"), ("POST", "/api/v1/auth/empresa/"),
            ("GET", "/api/v1/empresas/me/dashboard/"), ("PATCH", "/api/v1/empresas/me/"),
            ("POST", "/api/v1/convocatorias/"), ("PATCH", f"/api/v1/convocatorias/{ficha.pk}/"),
            ("POST", "/api/v1/convocatorias/transparencia/"), ("GET", f"/api/v1/convocatorias/{ficha.pk}/edicion/"),
        )

    def test_registro_y_dashboard_pendiente(self):
        self.abrir("registro")
        self.pantalla("Registrar empresa")
        self.llenar({
            "empresa.ruc": "20900000045", "empresa.razon_social": "Empresa Pendiente Demo",
            "reclutador.username": "registro_demo", "reclutador.password1": self.clave,
            "reclutador.password2": self.clave, "reclutador.nombres": "Equipo", "reclutador.ap_paterno": "Demo",
        })
        self.boton("Enviar registro")
        self.pantalla("Registro enviado")
        self.ingresar_empresa("registro_demo")
        self.texto("En verificación")
        self.assertFalse(self.driver.find_elements(By.LINK_TEXT, "Publicar convocatoria"))
        self.api_usada(("POST", "/api/v1/empresas/"), ("POST", "/api/v1/auth/empresa/"),
                       ("GET", "/api/v1/empresas/me/dashboard/"))

    def test_registro_invalido_conserva_los_datos_del_formulario(self):
        self.abrir("registro")
        self.pantalla("Registrar empresa")
        self.llenar({
            "empresa.ruc": "2090000045", "empresa.razon_social": "Registro inválido",
            "reclutador.username": "registro_invalido", "reclutador.password1": self.clave,
            "reclutador.password2": self.clave, "reclutador.nombres": "Equipo", "reclutador.ap_paterno": "Demo",
        })
        self.boton("Enviar registro")
        self.texto("11 dígitos")
        self.assertEqual(self.driver.find_element(By.NAME, "empresa.ruc").get_attribute("value"), "2090000045")
        self.assertFalse(Empresa.objects.filter(razon_social="Registro inválido").exists())

    def test_portada_ayuda_y_paginas_legales_en_el_mismo_frontend(self):
        self.abrir()
        self.pantalla("Encuentra tu oportunidad ideal")
        self.texto("EGRESADO / ESTUDIANTE")
        self.texto("EMPRESA / RECLUTADOR")
        self.assertTrue(self.driver.find_elements(By.CSS_SELECTOR, 'a[href="mailto:empleabilidad@unsa.edu.pe"]'))
        recursos = self.driver.execute_async_script("""
            const done = arguments[0];
            navigator.serviceWorker.ready.then(async (registro) => {
              const cache = await caches.open("conecta-frontend-v3");
              done({scope: registro.scope, rutas: (await cache.keys()).map(req => new URL(req.url).pathname)});
            }).catch(() => done(null));
        """)
        self.assertEqual(recursos["scope"], self.live_server_url + "/")
        self.assertIn("/app.js", recursos["rutas"])
        self.assertIn("/icon-512-maskable.png", recursos["rutas"])
        self.assertTrue(all(ruta == "/" or ruta.removeprefix("/") in RECURSOS for ruta in recursos["rutas"]))
        for ruta, titulo in (("como-funciona", "Cómo funciona"), ("terminos", "Términos y condiciones"),
                             ("privacidad", "Política de Privacidad")):
            self.abrir(ruta)
            self.pantalla(titulo)
        self.abrir("ayuda")
        self.pantalla("Acceso requerido")
        usuario = get_user_model().objects.create_user("ayuda_talento", email="ayuda.talento@unsa.edu.pe")
        self.iniciar_google(usuario)
        self.pantalla("Completa tu perfil")
        self.driver.execute_script("location.hash = '/ayuda'")
        self.pantalla("Ayuda")
        self.texto("¿Qué significa el % de compatibilidad?")
        self.api_usada(("GET", "/api/v1/inicio/"), ("POST", "/api/v1/auth/institucional/"))

    @override_settings(DEBUG=True, DEMO_MODE=True, FRONTEND_DEMO_LOGIN=True)
    def test_acceso_demo_con_credenciales_sinteticas(self):
        usuario = get_user_model().objects.create_user("demo_admin", email="demo.admin@unsa.edu.pe",
                                                      password=self.clave)
        AdminAllowlist.objects.create(email=usuario.email)
        self.abrir("login")
        self.pantalla("Iniciar sesión")
        self.driver.find_element(By.CSS_SELECTOR, "details summary").click()
        self.llenar({"rol": "admin", "password": self.clave})
        self.boton("Entrar a la demostración")
        self.pantalla("Bandeja de revisión")
        self.api_usada(("POST", "/api/v1/auth/demo/"), ("GET", "/api/v1/admin/convocatorias/"))

    def test_shell_independiente_consume_api_y_canjea_sesion_en_otro_puerto(self):
        usuario = get_user_model().objects.create_user("talento_origen", email="origen.navegador@unsa.edu.pe")
        sesion, _ = sesion_social(usuario)
        reclutador, empresa = self.empresa()
        convocatoria = self.convocatoria(empresa, "pendiente")
        admin = get_user_model().objects.create_user("admin_origen", email="admin.origen@unsa.edu.pe")
        AdminAllowlist.objects.create(email=admin.email)
        sesion_admin, _ = sesion_social(admin)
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
                        self.driver.get(self.live_server_url + "/")
                        self.pantalla("Encuentra tu oportunidad ideal")
                        for nombre, valor in sesion.cookies.items():
                            self.driver.add_cookie({"name": nombre, "value": valor.value, "path": "/"})
                        self.driver.get(origen)
                        self.pantalla("Encuentra tu oportunidad ideal")
                        self.driver.get(origen + "/#/google")
                        self.pantalla("Completa tu perfil")
                        self.assertTrue(self.driver.current_url.startswith(origen))
                        self.api_usada(("GET", "/api/v1/inicio/"), ("POST", "/api/v1/auth/institucional/"),
                                       ("GET", "/api/v1/usuarios/me/perfil/"))
                        self.ingresar_empresa(reclutador.username, origen=origen)
                        self.driver.execute_script("location.hash = arguments[0]", f"/empresa/convocatorias/{convocatoria.pk}")
                        self.pantalla("Editar convocatoria")
                        self.wait.until(lambda d: "%" in d.find_element(By.CSS_SELECTOR, "[data-puntaje]").text)
                        self.api_usada(("GET", f"/api/v1/convocatorias/{convocatoria.pk}/edicion/"),
                                       ("POST", "/api/v1/convocatorias/transparencia/"))
                        self.driver.get(self.live_server_url + "/icon-192.png")
                        for nombre, valor in sesion_admin.cookies.items():
                            self.driver.add_cookie({"name": nombre, "value": valor.value, "path": "/"})
                        self.driver.get(origen + "/#/google")
                        self.pantalla("Bandeja de revisión")
                        self.driver.execute_script("location.hash = arguments[0]", f"/moderacion/{convocatoria.pk}")
                        self.pantalla("Revisar convocatoria")
                        self.texto(empresa.ruc)
                        self.api_usada(("GET", f"/api/v1/admin/convocatorias/{convocatoria.pk}/"))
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
        self.llenar({"comentario": "Completa la información de los requisitos."})
        self.boton("Observar")
        self.texto("Revisión guardada")
        ficha.refresh_from_db()
        self.assertEqual(ficha.estado, "observada")
        self.assertTrue(Notificacion.objects.filter(usuario=reclutador).exists())
        empresa_lote = Empresa.objects.create(ruc="20900000048", razon_social="Empresa de aprobación masiva")
        otra = self.convocatoria(empresa_lote, "pendiente")
        otra.titulo = "Convocatoria distinta para aprobación en lote"
        otra.transparencia_pct = 82
        otra.save(update_fields=["titulo", "transparencia_pct"])
        self.enlace("Bandeja")
        self.pantalla("Bandeja de revisión")
        self.texto(otra.titulo)
        casilla = self.driver.find_element(By.CSS_SELECTOR, f"input[name=ids][value=\x27{otra.pk}\x27]")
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

    def test_sidebar_movil_conserva_menu_por_rol_y_overlay(self):
        cuenta, _ = self.empresa()
        self.driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
            "width": 390, "height": 844, "deviceScaleFactor": 1, "mobile": True,
        })
        self.ingresar_empresa(cuenta.username)
        toggle = self.driver.find_element(By.CSS_SELECTOR, "button[aria-controls=menu-panel]")
        self.assertEqual(toggle.get_attribute("aria-expanded"), "false")
        self.assertFalse(self.driver.find_elements(By.CSS_SELECTOR, "nav a[href='#/moderacion']"))
        toggle.click()
        self.wait.until(lambda _: toggle.get_attribute("aria-expanded") == "true")
        self.wait.until(lambda d: "Perfil de empresa" in d.find_element(By.ID, "menu-panel").text)
        toggle.send_keys(Keys.ESCAPE)
        self.wait.until(lambda _: toggle.get_attribute("aria-expanded") == "false")
        self.api_usada(("POST", "/api/v1/auth/empresa/"), ("GET", "/api/v1/empresas/me/dashboard/"))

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
        self.enlace("Cerrar sesión")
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
