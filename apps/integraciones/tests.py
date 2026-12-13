"""Tests del adaptador de padrón y el endpoint de validación de DNI (Eje 2)."""

from django.core.management import call_command
from django.test import TestCase

from .padron import consultar_dni, dni_valido

class PadronTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_taxonomia")

    def test_dni_valido_formato(self):
        self.assertTrue(dni_valido("12345678"))
        self.assertFalse(dni_valido("123"))
        self.assertFalse(dni_valido("abcdefgh"))
        self.assertFalse(dni_valido(""))

    def test_consultar_dni_existente(self):
        r = consultar_dni("12345678")
        self.assertIsNotNone(r)
        self.assertEqual(r.carrera, "Ingeniería Industrial")
        self.assertEqual(r.estado_academico, "egresado")
        self.assertEqual(r.fuente, "UNSA")

    def test_consultar_dni_inexistente(self):
        self.assertIsNone(consultar_dni("00000000"))
