from django.contrib.auth import get_user_model
from django.db import IntegrityError, connection, transaction
from django.db.models import ProtectedError
from django.test import TestCase

from apps.taxonomia.aplicacion.catalogo import carreras_por_ids, expandir
from apps.taxonomia.models import Area, Carrera, Facultad, GrupoAfin
from apps.usuarios.aplicacion.contratos import (
    actor_autenticado, contar_talentos, destinatario_con_talento, destinatarios_con_talento,
    perfil_matching, registrar_cuenta_reclutador,
)
from apps.usuarios.models import CarreraExtra, PerfilTalento


class ContratosTalentoTests(TestCase):
    def setUp(self):
        area = Area.objects.create(nombre="Área de prueba")
        facultad = Facultad.objects.create(nombre="Facultad de prueba", area=area)
        self.carrera = Carrera.objects.create(nombre="Carrera de prueba", facultad=facultad)
        self.inactiva = Carrera.objects.create(nombre="Inactiva", facultad=facultad, activa=False)
        self.cuenta = get_user_model().objects.create_user("talento", email="talento@example.invalid")
        self.perfil = PerfilTalento.objects.create(usuario=self.cuenta, carrera_id=self.carrera.pk,
                                                  estado_academico="egresado")
        CarreraExtra.objects.create(perfil=self.perfil, carrera_id=self.inactiva.pk)

    def test_proyecciones_historicas_y_destinatarios(self):
        datos = perfil_matching(self.cuenta.pk)
        self.assertEqual(datos.carrera_id, self.carrera.pk)
        self.assertEqual(datos.carreras_extra_ids, {self.inactiva.pk})
        self.assertFalse(carreras_por_ids([self.inactiva.pk])[self.inactiva.pk].activa)
        self.assertEqual(expandir([("facultad", self.carrera.facultad_id)]), {self.carrera.pk})
        self.assertEqual(contar_talentos([self.carrera.pk], ["egresado"]), 1)
        self.assertEqual(destinatario_con_talento(self.cuenta.pk).correo, "talento@example.invalid")
        self.assertEqual(destinatarios_con_talento("comunicado")[0].correo, "")
        self.assertEqual(actor_autenticado(
            registrar_cuenta_reclutador("empresa", "", "credencial-de-prueba")
        ).rol, "reclutador")

    def test_proteccion_de_carrera_desde_orm_y_postgresql(self):
        for carrera in (self.carrera, self.inactiva):
            with self.assertRaises(ProtectedError), transaction.atomic():
                Carrera.objects.filter(pk=carrera.pk).delete()
        grupo = GrupoAfin.objects.create(nombre="Grupo de prueba")
        solo_grupo = Carrera.objects.create(nombre="Asociación de prueba", facultad=self.carrera.facultad)
        grupo.carreras.add(solo_grupo)
        with self.assertRaises(ProtectedError), transaction.atomic():
            solo_grupo.delete()
        if connection.vendor == "postgresql":
            with self.assertRaises(IntegrityError), transaction.atomic(), connection.cursor() as cursor:
                cursor.execute("DELETE FROM taxonomia_carrera WHERE id = %s", [self.inactiva.pk])
                cursor.execute("SET CONSTRAINTS ALL IMMEDIATE")
