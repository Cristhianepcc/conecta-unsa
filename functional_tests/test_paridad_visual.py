"""Capturas comparables sobre datos sintéticos en PostgreSQL."""

import json
import os
from datetime import timedelta
from pathlib import Path
from secrets import token_urlsafe
from unittest import skipUnless
from urllib.parse import urlsplit

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.core.management import call_command
from django.test import override_settings
from django.utils import timezone
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from apps.convocatorias.models import Convocatoria, InteraccionConvocatoria
from apps.core.models import AdminAllowlist
from apps.empresas.models import Empresa, Reclutador
from apps.notificaciones.models import Notificacion
from apps.taxonomia.models import Carrera
from apps.usuarios.models import Credencial, PerfilTalento
from apps.usuarios.services import resolver_rol
from conecta_unsa.api.test_autenticacion import sesion_social


@skipUnless(os.getenv("BLOQUE9_CAPTURAS"), "Define BLOQUE9_CAPTURAS para producir evidencia visual.")
@override_settings(DEMO_MODE=False)
class CapturasParidad(StaticLiveServerTestCase):
    def setUp(self):
        opciones = Options()
        for argumento in ("--headless", "--no-sandbox", "--disable-dev-shm-usage", "--lang=es-PE"):
            opciones.add_argument(argumento)
        opciones.set_capability("pageLoadStrategy", "eager")
        opciones.set_capability("goog:loggingPrefs", {"performance": "ALL"})
        self.chrome = webdriver.Chrome(options=opciones)
        self.addCleanup(self.chrome.quit)
        self.espera = WebDriverWait(self.chrome, 24)
        self.clave = token_urlsafe(24)
        for comando in ("seed_taxonomia", "seed_config", "seed_elegibilidad"):
            call_command(comando, verbosity=0)
        usuarios = get_user_model().objects
        self.talento = usuarios.create_user("talento_visual", first_name="Talento", last_name="Ejemplo",
                                           email="talento.visual@unsa.edu.pe")
        self.nuevo = usuarios.create_user("alta_visual", first_name="Perfil", last_name="Ejemplo",
                                         email="alta.visual@unsa.edu.pe")
        self.empresa = usuarios.create_user("empresa_visual", first_name="Equipo", last_name="Ejemplo", password=self.clave)
        self.admin = usuarios.create_user("admin_visual", first_name="Moderación", last_name="Ejemplo",
                                         email="moderador.visual@unsa.edu.pe")
        AdminAllowlist.objects.create(email=self.admin.email)
        resolver_rol(self.admin)
        self.empresa.perfil.rol = "reclutador"
        self.empresa.perfil.save(update_fields=["rol"])
        self.talento.perfil.perfil_completo = True
        self.talento.perfil.save(update_fields=["perfil_completo"])
        carrera = Carrera.objects.get(nombre="Ingeniería Industrial")
        ficha = PerfilTalento.objects.create(usuario=self.talento, carrera_id=carrera.pk, estado_academico="egresado",
                                             tipos_preferidos=["empleo"], cred_activa=True, cred_slug="talento-visual",
                                             identidad_verificada=True, identidad_verificada_en=timezone.now())
        Credencial.objects.create(perfil=ficha, tipo="idioma", detalle="Inglés intermedio · ejemplo",
                                  visible_para_empresas=True)
        empresa = Empresa.objects.create(ruc="20900000042", razon_social="Organización de Ejemplo",
                                         estado="activa", descripcion="Empresa sintética para la comparación visual.",
                                         web="https://example.invalid/", tipo="sac", direccion="Arequipa",
                                         logo_url="/static/img/LOGO_UNSA.png", banner_url="/static/img/landing-pabello.jpg")
        Reclutador.objects.create(usuario=self.empresa, empresa=empresa, nombres="Equipo", ap_paterno="Ejemplo")
        datos = dict(empresa_id=empresa.pk, tipo="empleo", descripcion="Participa en un proyecto de análisis de "
                     "indicadores y mejora de procesos. Esta publicación es sintética.",
                     modalidad="hibrido", ubicacion="Arequipa", duracion_estimada="6 meses",
                     fecha_limite=timezone.localdate() + timedelta(days=28), regimen="Sector privado",
                     medio_postulacion="https://example.invalid/postular", email_contacto="empleo@example.invalid",
                     no_discriminacion=True, transparencia_pct=82, banda_salarial_min="1600.00",
                     banda_salarial_max="2300.00")
        self.publicada = Convocatoria.objects.create(titulo="Analista de ingeniería", estado="publicada",
                                                    fecha_publicacion=timezone.now(), **datos)
        self.pendiente = Convocatoria.objects.create(titulo="Asistencia de proyectos", estado="pendiente", **datos)
        Convocatoria.objects.create(titulo="Asistencia de proyectos técnicos", estado="borrador", **datos)
        self.observada = Convocatoria.objects.create(titulo="Diseño de procedimientos", estado="observada",
                                                    comentario_revision="Completa la descripción del puesto.", **datos)
        self.caducada = Convocatoria.objects.create(
            titulo="Proyecto anterior de ingeniería", estado="caducada",
            **{**datos, "fecha_limite": timezone.localdate() - timedelta(days=1), "salario_confidencial": True},
        )
        for conv in (self.publicada, self.pendiente, self.observada, self.caducada):
            conv.reemplazar_carreras_objetivo((carrera.pk,))
        self.restaurar_interacciones()
        Notificacion.objects.create(usuario=self.talento, mensaje="Comunicado de ejemplo para la comunidad.")
        Notificacion.objects.create(usuario=self.talento, tipo="observada", mensaje="Aviso operativo de ejemplo.")
        self.sesiones = {u.pk: sesion_social(u)[0] for u in (self.talento, self.nuevo, self.admin)}
        from django.test import Client
        cliente = Client()
        cliente.force_login(self.empresa)
        self.sesiones[self.empresa.pk] = cliente

    def traza_paginas(self):
        pub, pend, obs = self.publicada.pk, self.pendiente.pk, self.observada.pk
        return [
            ("portada", "/", "", None, "Encuentra"),
            ("acceso", "/usuarios/login/", "login", None, "Iniciar sesión"),
            ("registro", "/empresas/registro/", "registro", None, "Registra"),
            ("alta-perfil", "/usuarios/completar-perfil/", "perfil", self.nuevo, "Completa"),
            ("feed", "/usuarios/dashboard/", "feed", self.talento, "convocatoria"),
            ("preferencias", "/usuarios/perfil/", "perfil", self.talento, "Preferencias"),
            ("credenciales", "/usuarios/perfil/credencial-publica/", "credencial", self.talento, "Credencial"),
            ("credencial-publica", "/usuarios/credencial/talento-visual/", "credenciales-publicas/talento-visual", None, "Talento"),
            ("detalle", f"/convocatorias/{pub}/", f"convocatorias/{pub}", self.talento, "Analista de ingeniería"),
            ("guardadas", "/usuarios/guardadas/", "guardadas", self.talento, "guardadas"),
            ("historial", "/usuarios/historial/", "historial", self.talento, "Historial"),
            ("empresa", "/empresas/dashboard/", "empresa", self.empresa, "Organización de Ejemplo"),
            ("perfil-empresa", "/empresas/perfil/", "empresa/perfil", self.empresa, "perfil"),
            ("publicar", "/empresas/publicar/", "empresa/convocatorias/nueva", self.empresa, "Publicar convocatoria"),
            ("editar", f"/empresas/convocatoria/{obs}/editar/", f"empresa/convocatorias/{obs}", self.empresa, "Corregir convocatoria"),
            ("notificaciones", "/notificaciones/", "notificaciones", self.talento, "Notificaciones"),
            ("comunicados", "/notificaciones/institucionales/", "comunicados", self.talento, "institucionales"),
            ("administracion", "/panel-admin/", "moderacion", self.admin, "Asistencia de proyectos"),
            ("revision", f"/panel-admin/convocatoria/{pend}/", f"moderacion/{pend}", self.admin, "Asistencia de proyectos"),
        ]

    def navegar(self, ruta, usuario, resto, api=False):
        self.chrome.get(self.live_server_url + "/static/img/pwa/icon-192.png")
        self.chrome.delete_all_cookies()
        if usuario:
            for nombre, cookie in self.sesiones[usuario.pk].cookies.items():
                self.chrome.add_cookie({"name": nombre, "value": cookie.value, "path": "/"})
        if not api:
            self.chrome.get(self.live_server_url + ruta)
        elif not usuario:
            self.chrome.get(self.live_server_url + "/app/#/" + resto)
        elif usuario == self.empresa:
            self.chrome.get(self.live_server_url + "/app/#/login")
            self.espera.until(lambda d: d.find_element(By.CSS_SELECTOR, "[role=tab][data-puerta=empresa]")).click()
            self.espera.until(lambda d: d.find_element(By.NAME, "username").is_displayed())
            self.chrome.find_element(By.NAME, "username").send_keys(usuario.username)
            form = self.chrome.find_element(By.NAME, "password")
            form.send_keys(self.clave)
            self.chrome.find_element(By.CSS_SELECTOR, "form[data-accion=login-empresa] button[type=submit]").click()
            self.espera.until(lambda d: d.current_url.endswith("#/empresa"))
            self.chrome.execute_script("location.hash = arguments[0]", "/" + resto)
        else:
            self.chrome.get(self.live_server_url + "/app/#/google")
            self.espera.until(lambda d: not d.current_url.endswith("#/google"))
            self.chrome.execute_script("location.hash = arguments[0]", "/" + resto)

    def restaurar_interacciones(self):
        InteraccionConvocatoria.objects.all().delete()
        for tipo in ("vista", "guardada"):
            for convocatoria in (self.caducada, self.publicada):
                InteraccionConvocatoria.objects.create(usuario=self.talento, convocatoria=convocatoria, tipo=tipo)

    def peticiones(self):
        peticiones = set()
        for entrada in self.chrome.get_log("performance"):
            mensaje = json.loads(entrada["message"])["message"]
            if mensaje["method"] != "Network.requestWillBeSent":
                continue
            req = mensaje["params"]["request"]
            url = urlsplit(req["url"])
            if url.scheme not in ("http", "https"):
                continue
            if url.netloc != urlsplit(self.live_server_url).netloc:
                clase = "recurso externo"
                destino = url.hostname
            elif url.path.startswith("/api/v1/"):
                clase, destino = "REST", url.path
            elif url.path.startswith(("/frontend/", "/accounts/")):
                clase, destino = "puente institucional", url.path
            elif url.path.startswith("/media/"):
                clase, destino = "archivo multimedia", url.path
            elif url.path.startswith(("/app/", "/static/")) or url.path == "/favicon.ico":
                clase, destino = "recurso estático", url.path
            else:
                clase, destino = "otra navegación local", url.path
            peticiones.add((clase, req["method"], destino))
        return [{"clase": c, "metodo": m, "ruta": r} for c, m, r in sorted(peticiones)]

    def test_capturas(self):
        salida = Path(os.environ["BLOQUE9_CAPTURAS"])
        salida.mkdir(parents=True, exist_ok=True)
        evidencia = []
        traza = {}
        api = os.getenv("BLOQUE9_API") == "1"
        for pantalla, ancho, alto in (("escritorio", 1360, 960), ("movil", 390, 844)):
            self.chrome.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
                "width": ancho, "height": alto, "deviceScaleFactor": 1, "mobile": pantalla == "movil",
            })
            for nombre, ruta, resto, usuario, texto in self.traza_paginas():
                with self.subTest(pantalla=pantalla, pagina=nombre):
                    # Las vistas HTML marcan el buzón al abrirlo. Cada captura inicia con el mismo estado.
                    Notificacion.objects.update(leido=False)
                    self.restaurar_interacciones()
                    self.chrome.get_log("performance")
                    self.navegar(ruta, usuario, resto, api)
                    self.espera.until(lambda d: texto.casefold() in d.find_element(By.TAG_NAME, "body").text.casefold(),
                                     f"{nombre}: {texto}")
                    datos_visibles = {
                        "portada": ("1", "1600"),
                        "feed": ("Hola, Talento Ejemplo", "1600"),
                        "credencial-publica": ("TALENTO-VISUAL", "Identidad verificada por la UNSA", "Validada"),
                        "guardadas": ("Proyecto anterior de ingeniería", "% compatible"),
                        "historial": ("Proyecto anterior de ingeniería", "% compatible"),
                        "empresa": ("Completa la descripción del puesto.",),
                        "editar": ("Completa la descripción del puesto.",),
                        "revision": ("20900000042", "Asistencia de proyectos técnicos"),
                    }
                    cuerpo = self.chrome.find_element(By.TAG_NAME, "body").text
                    for valor in datos_visibles.get(nombre, ()):
                        self.assertIn(valor, cuerpo)
                    if nombre == "editar":
                        contacto = self.chrome.find_element(By.NAME, "email_contacto")
                        self.assertEqual(contacto.get_attribute("value"), "empleo@example.invalid")
                    self.chrome.execute_async_script("const done=arguments[0]; document.fonts.ready.then(() => done());")
                    self.espera.until(lambda d: d.execute_script("return Boolean(window.Alpine && window.lucide && window.tailwind)"),
                                     "Bibliotecas visuales no cargadas")
                    if api and nombre in ("publicar", "editar"):
                        self.espera.until(lambda d: "%" in d.find_element(By.CSS_SELECTOR, "[data-puntaje]").text)
                    self.chrome.execute_async_script("const done=arguments[0]; requestAnimationFrame(() => requestAnimationFrame(() => done()));")
                    metricas = self.chrome.execute_script("""
                        return {inter: [...document.fonts].some(f => f.family.includes('Inter') && f.status === 'loaded'),
                                viewport: [innerWidth, innerHeight],
                                anchoDocumento: document.documentElement.scrollWidth,
                                iconos: document.querySelectorAll('svg.lucide').length}
                    """)
                    self.assertTrue(metricas["inter"], "Inter debe estar cargada para una comparación válida.")
                    if pantalla == "movil" and nombre in ("portada", "perfil-empresa"):
                        self.assertEqual(metricas["viewport"][0], ancho)
                        self.assertLessEqual(metricas["anchoDocumento"], ancho)
                    archivo = f"{nombre}-{pantalla}.png"
                    self.assertTrue(self.chrome.save_screenshot(str(salida / archivo)))
                    evidencia.append({"captura": archivo, "ruta": ruta if not api else "#/" + resto, **metricas})
                    traza[archivo] = self.peticiones()
                    if api:
                        self.assertFalse([p for p in traza[archivo] if p["clase"] == "otra navegación local"])
                        if nombre == "credencial-publica":
                            self.assertTrue(self.chrome.find_elements(By.CSS_SELECTOR, "[data-qr] svg"))
        (salida / "peticiones.json").write_text(json.dumps(traza, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (salida / "medidas.json").write_text(json.dumps(evidencia, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
