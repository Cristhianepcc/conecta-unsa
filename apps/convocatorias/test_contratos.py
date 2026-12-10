from datetime import date
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.convocatorias.aplicacion.consultas import candidata_por_id, datos_panel_empresa, ids_guardados
from apps.convocatorias.aplicacion.editor import enviar
from apps.convocatorias.models import Convocatoria, ESTADO_OBSERVADA, ESTADO_PENDIENTE, ESTADO_PUBLICADA
from apps.empresas.models import Empresa, Reclutador
from apps.notificaciones.models import Notificacion
from apps.usuarios.aplicacion.contratos import Actor
from conecta_unsa.composicion.moderacion import revisar


class ContratosConvocatoriaTests(TestCase):
    def setUp(self):
        self.empresa = Empresa.objects.create(ruc="12345678901", razon_social="Entidad", estado="activa")
        self.convocatoria = Convocatoria.objects.create(
            empresa_id=self.empresa.pk, titulo="Pendiente", tipo="empleo", estado=ESTADO_PENDIENTE,
        )
        self.actor = Actor(102, "admin", True)

    def test_observacion_sin_reclutador_es_valida(self):
        resultado = revisar(self.actor, self.convocatoria.pk, "observar", "Completa los datos")
        self.assertEqual(resultado["estado"], ESTADO_OBSERVADA)
        self.assertFalse(Notificacion.objects.exists())

    def test_fallo_de_aviso_revierte_estado_y_comentario(self):
        cuenta = get_user_model().objects.create_user("reclutador_observado")
        Reclutador.objects.create(usuario=cuenta, empresa=self.empresa)
        with patch("conecta_unsa.composicion.moderacion.crear_aviso_observacion", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                revisar(self.actor, self.convocatoria.pk, "observar", "Completa los datos")
        self.convocatoria.refresh_from_db()
        self.assertEqual(self.convocatoria.estado, ESTADO_PENDIENTE)
        self.assertEqual(self.convocatoria.comentario_revision, "")

    def test_envio_preserva_borrador_si_faltan_reglas_de_negocio(self):
        cuenta = get_user_model().objects.create_user("reclutador_editor")
        Reclutador.objects.create(usuario=cuenta, empresa=self.empresa)
        resultado = enviar(Actor(cuenta.pk, "reclutador", True), {"tipo": "empleo", "titulo": "Oferta"})
        self.assertTrue(resultado.errores)
        self.assertEqual(resultado.estado, "borrador")
        self.assertEqual(candidata_por_id(resultado.id).empresa.id, self.empresa.pk)

    def test_panel_cuenta_estados_de_la_empresa(self):
        Convocatoria.objects.create(
            empresa_id=self.empresa.pk, titulo="Publicada", tipo="empleo", estado=ESTADO_PUBLICADA,
        )
        otra = Empresa.objects.create(ruc="12345678902", razon_social="Otra entidad")
        Convocatoria.objects.create(
            empresa_id=otra.pk, titulo="Ajena", tipo="empleo", estado=ESTADO_PUBLICADA,
        )
        self.assertEqual(
            datos_panel_empresa(self.empresa.pk, date.today())["conteos"],
            {ESTADO_PENDIENTE: 1, ESTADO_PUBLICADA: 1},
        )

    def test_guardar_solo_redirige_a_la_misma_aplicacion(self):
        cuenta = get_user_model().objects.create_user("talento_guardado")
        self.client.force_login(cuenta)
        guardar = reverse("convocatorias:guardar", args=[self.convocatoria.pk])
        detalle = reverse("convocatorias:detalle", args=[self.convocatoria.pk])
        guardadas = reverse("usuarios:guardadas")
        externo = self.client.post(guardar, {"next": "https://example.invalid/"})
        self.assertRedirects(externo, detalle, fetch_redirect_response=False)
        self.assertEqual(ids_guardados(cuenta.pk), {self.convocatoria.pk})

        interno = self.client.post(guardar, {"next": guardadas})
        self.assertRedirects(interno, guardadas, fetch_redirect_response=False)
        self.assertEqual(ids_guardados(cuenta.pk), set())
