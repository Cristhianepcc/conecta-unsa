"""Contratos de rol, destino y creación de perfiles."""
from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.core.models import AdminAllowlist
from apps.usuarios.aplicacion.contratos import actor_rest
from apps.usuarios.models import Perfil, ROL_ADMIN, ROL_EGRESADO
from apps.usuarios.services import resolver_rol

User = get_user_model()


class RuteoRolTests(TestCase):
    def test_ca3__correo_en_allowlist_es_admin(self):
        """CA-3: un correo en AdminAllowlist se enruta al panel admin."""
        AdminAllowlist.objects.create(email="jefe@unsa.edu.pe")
        user = User.objects.create_user("jefe", email="jefe@unsa.edu.pe", password="x")
        self.assertEqual(resolver_rol(user), ROL_ADMIN)
        self.assertEqual(actor_rest(user.pk).destino, "panel-admin")

    def test_ca3__correo_fuera_de_allowlist_es_egresado(self):
        """CA-3: un correo fuera de la allowlist es egresado."""
        user = User.objects.create_user("ana", email="ana@gmail.com", password="x")
        self.assertEqual(resolver_rol(user), ROL_EGRESADO)

    def test_ca3__allowlist_case_insensitive(self):
        """CA-3: la allowlist no distingue mayúsculas/minúsculas."""
        AdminAllowlist.objects.create(email="Jefe@UNSA.edu.pe")
        user = User.objects.create_user("j2", email="jefe@unsa.edu.pe", password="x")
        self.assertEqual(resolver_rol(user), ROL_ADMIN)

    def test_ca2__primer_ingreso_va_a_completar_perfil(self):
        """CA-2: egresado sin perfil completo se enruta a completar-perfil."""
        user = User.objects.create_user("nuevo", email="nuevo@gmail.com", password="x")
        self.assertEqual(actor_rest(user.pk).destino, "completar-perfil")

    def test__egresado_con_perfil_completo_va_a_dashboard(self):
        user = User.objects.create_user("vet", email="vet@gmail.com", password="x")
        user.perfil.perfil_completo = True
        user.perfil.save()
        self.assertEqual(actor_rest(user.pk).destino, "dashboard-egresado")


class SenalPerfilTests(TestCase):
    def test_crea_perfil_al_registrar_cuenta(self):
        usuario = User.objects.create_user("perfil_por_senal")
        self.assertTrue(Perfil.objects.filter(user=usuario, rol=ROL_EGRESADO).exists())
