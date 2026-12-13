from datetime import date
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.core.exceptions import ValidationError

from apps.convocatorias.aplicacion.consultas import datos_panel_empresa
from apps.convocatorias.aplicacion.editor import publicar_rest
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

    def test_envio_invalido_no_persiste_borrador(self):
        cuenta = get_user_model().objects.create_user("reclutador_editor")
        Reclutador.objects.create(usuario=cuenta, empresa=self.empresa)
        with self.assertRaises(ValidationError):
            publicar_rest(Actor(cuenta.pk, "reclutador", True), {"tipo": "empleo", "titulo": "Oferta"})
        self.assertFalse(Convocatoria.objects.filter(titulo="Oferta").exists())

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
