from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.empresas.aplicacion.contratos import (
    empresa_de_reclutador, empresa_para_publicacion, fichas_empresa, reclutador_de_empresa,
)
from apps.empresas.models import Empresa, Reclutador


class ContratoEmpresaTests(TestCase):
    def test_estado_vinculo_y_fichas_en_lote(self):
        registrada = Empresa.objects.create(ruc="00000000001", razon_social="Registrada", estado="activa")
        referencial = Empresa.objects.create(ruc="00000000002", razon_social="Referencial", estado="activa")
        usuario = get_user_model().objects.create_user("c08_prueba")
        Reclutador.objects.create(usuario=usuario, empresa=registrada)
        with self.assertNumQueries(1):
            fichas = fichas_empresa([registrada.pk, referencial.pk])
        self.assertTrue(fichas[registrada.pk].verificada)
        self.assertTrue(fichas[referencial.pk].es_referencial)
        self.assertFalse(fichas[referencial.pk].verificada)
        self.assertEqual(empresa_de_reclutador(usuario.pk), registrada.pk)
        self.assertEqual(reclutador_de_empresa(registrada.pk), usuario.pk)
        self.assertIsNone(reclutador_de_empresa(referencial.pk))
        self.assertIsNone(empresa_para_publicacion(9999))
