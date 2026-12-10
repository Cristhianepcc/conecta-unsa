from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.convocatorias.aplicacion.consultas import candidata_por_id
from apps.convocatorias.aplicacion.editor import enviar
from apps.convocatorias.models import Convocatoria, ESTADO_OBSERVADA, ESTADO_PENDIENTE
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
