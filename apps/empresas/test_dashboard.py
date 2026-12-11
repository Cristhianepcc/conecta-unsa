"""Tests de la feature 11-dashboard-empresa (criterios EARS)."""

from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from apps.usuarios.infraestructura.jwt import emitir

from apps.core import constants
from apps.convocatorias.models import (
    CREADA_POR_EMPRESA,
    ESTADO_OBSERVADA,
    ESTADO_PENDIENTE,
    ESTADO_PUBLICADA,
    Convocatoria,
)
from apps.taxonomia.models import Carrera

from .models import ESTADO_ACTIVA, ESTADO_PENDIENTE as EMP_PENDIENTE, Empresa, Reclutador

User = get_user_model()


class BaseEmpresaDash(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_config")
        call_command("seed_taxonomia")
        call_command("seed_elegibilidad")
        cls.sistemas = Carrera.objects.get(nombre="Ingeniería de Sistemas")

    _ruc = 22000000000

    def _empresa_con_login(self, estado=ESTADO_ACTIVA, username="recl"):
        from apps.usuarios.models import ROL_RECLUTADOR

        BaseEmpresaDash._ruc += 1
        empresa = Empresa.objects.create(
            ruc=str(BaseEmpresaDash._ruc), razon_social="Empresa Dash", estado=estado
        )
        user = User.objects.create_user(username, password="x")
        user.perfil.rol = ROL_RECLUTADOR
        user.perfil.save()
        Reclutador.objects.create(usuario=user, empresa=empresa, nombres="R", ap_paterno="X")
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + emitir(user)["access"])
        return empresa

    def _datos_conv(self, **kw):
        datos = dict(
            tipo=constants.TIPO_EMPLEO,
            titulo="Analista",
            descripcion="x" * 120,
            modalidad="remoto",
            ubicacion="Arequipa",
            duracion_estimada="6 meses",
            fecha_limite=(date.today() + timedelta(days=30)).isoformat(),
            medio_postulacion="https://x.pe/a",
            email_contacto="rrhh@x.pe",
            no_discriminacion=True,
            regimen="728",
            salario_confidencial=False,
        )
        datos.update(kw)
        return datos


class VerificacionTests(BaseEmpresaDash):
    def test_ca3__no_verificada_dashboard_limitado(self):
        """CA-3: empresa no verificada ve dashboard limitado y no puede publicar."""
        self._empresa_con_login(estado=EMP_PENDIENTE)
        resp = self.client.get(reverse("api_v1:empresa-dashboard"))
        self.assertIsNone(resp.json()["data"]["metricas"])
        resp2 = self.client.post(reverse("api_v1:convocatorias"), self._datos_conv(), format="json")
        self.assertEqual(resp2.status_code, 403)

    def test_ca3__verificada_ve_metricas(self):
        empresa = self._empresa_con_login()
        resp = self.client.get(reverse("api_v1:empresa-dashboard"))
        self.assertIsNotNone(resp.json()["data"]["metricas"])


class PublicarTests(BaseEmpresaDash):
    def test_ca2__publicar_crea_convocatoria(self):
        """CA-2: la empresa publica con el formulario (queda pendiente o auto-publicada)."""
        empresa = self._empresa_con_login()
        datos = self._datos_conv(carreras_objetivo=[self.sistemas.id])
        resp = self.client.post(reverse("api_v1:convocatorias"), datos, format="json")
        self.assertEqual(resp.status_code, 201)
        conv = Convocatoria.objects.get(titulo="Analista")
        self.assertEqual(conv.empresa_id, empresa.pk)
        self.assertEqual(conv.empresa.id, empresa.pk)
        self.assertEqual(conv.creada_por, CREADA_POR_EMPRESA)
        # Empresa verificada pero transparencia media → revisión (pendiente).
        self.assertIn(conv.estado, [ESTADO_PENDIENTE, ESTADO_PUBLICADA])

    def test_ca2__auto_publica_si_verde(self):
        empresa = self._empresa_con_login(username="recl2")
        datos = self._datos_conv(
            carreras_objetivo=[self.sistemas.id],
            banda_salarial_min="2500", banda_salarial_max="3500",
            vacantes=3, beneficios="EPS, capacitación", discapacidad=True,
        )
        self.client.post(reverse("api_v1:convocatorias"), datos, format="json")
        conv = Convocatoria.objects.get(titulo="Analista")
        self.assertEqual(conv.estado, ESTADO_PUBLICADA)  # verificada + 🟢 + sin alertas


class ObservadaTests(BaseEmpresaDash):
    def test_ca4__corregir_observada_vuelve_a_revision(self):
        """CA-4: una observada se corrige y vuelve a revisión (pendiente)."""
        empresa = self._empresa_con_login(username="recl3")
        conv = Convocatoria.objects.create(
            empresa=empresa, tipo=constants.TIPO_EMPLEO, titulo="Vieja",
            descripcion="x" * 120, modalidad="remoto", ubicacion="AQP",
            duracion_estimada="6m", fecha_limite=date.today() + timedelta(days=20),
            medio_postulacion="https://x.pe", email_contacto="a@x.pe",
            no_discriminacion=True, regimen="728", estado=ESTADO_OBSERVADA,
            comentario_revision="Agrega banda salarial.",
        )
        conv.reemplazar_carreras_objetivo(carrera.pk for carrera in [self.sistemas])
        datos = self._datos_conv(titulo="Vieja corregida", carreras_objetivo=[self.sistemas.id])
        self.client.patch(reverse("api_v1:convocatoria", args=[conv.id]), datos, format="json")
        conv.refresh_from_db()
        self.assertEqual(conv.titulo, "Vieja corregida")
        self.assertIn(conv.estado, [ESTADO_PENDIENTE, ESTADO_PUBLICADA])

    def test_ca4__muestra_comentario(self):
        empresa = self._empresa_con_login(username="recl4")
        conv = Convocatoria.objects.create(
            empresa=empresa, tipo=constants.TIPO_EMPLEO, titulo="Obs",
            estado=ESTADO_OBSERVADA, comentario_revision="Corrige el sueldo.",
        )
        resp = self.client.get(reverse("api_v1:convocatoria-edicion", args=[conv.id]))
        self.assertContains(resp, "Corrige el sueldo.")


class MetricasTests(BaseEmpresaDash):
    def test_ca5__metricas_calculadas(self):
        """CA-5: métricas propias calculadas de datos reales."""
        empresa = self._empresa_con_login(username="recl5")
        c = Convocatoria.objects.create(
            empresa=empresa, tipo=constants.TIPO_EMPLEO, titulo="Activa",
            estado=ESTADO_PUBLICADA, fecha_limite=date.today() + timedelta(days=10),
        )
        c.reemplazar_carreras_objetivo(carrera.pk for carrera in [self.sistemas])
        m = self.client.get(reverse("api_v1:empresa-dashboard")).json()["data"]["metricas"]
        self.assertEqual(m["activas"], 1)
        self.assertEqual(m["publicadas"], 1)
