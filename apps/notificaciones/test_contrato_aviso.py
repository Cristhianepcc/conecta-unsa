from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.notificaciones.aplicacion.avisos import crear_aviso_observacion
from apps.notificaciones.models import Notificacion


class ContratoAvisoTests(TestCase):
    def test_aviso_de_observacion_se_crea_para_el_reclutador_indicado(self):
        usuario = get_user_model().objects.create_user("c15_prueba")
        pk = crear_aviso_observacion(usuario.pk, 20, "Convocatoria de prueba", "Completa los campos")
        aviso = Notificacion.objects.get(pk=pk)
        self.assertEqual(aviso.usuario_id, usuario.pk)
        self.assertEqual(aviso.tipo, "observada")
        self.assertIn("Completa los campos", aviso.mensaje)
