from decimal import Decimal

from django.test import TestCase

from apps.core.aplicacion.configuracion import (
    admin_autorizado, estados_habilitados, parametros_convocatoria,
    pesos_transparencia, tipos_habilitados,
)
from apps.core.models import AdminAllowlist, ParametroLegal, PesoTransparencia, ReglaElegibilidad


class ConfiguracionContratoTests(TestCase):
    def test_parametros_invalidos_y_ausentes_preservan_defaults(self):
        ParametroLegal.objects.create(clave="rmv", valor="1120.50")
        ParametroLegal.objects.create(clave="limite_difusion_30d", valor="incorrecto")
        parametros = parametros_convocatoria()
        self.assertEqual(parametros.rmv, Decimal("1120.50"))
        self.assertEqual(parametros.limite_difusion_30d, 5)
        self.assertEqual(parametros.umbral_similitud_duplicado, Decimal("0.6"))

    def test_matriz_pesos_y_autorizacion_reflejan_configuracion(self):
        ReglaElegibilidad.objects.create(estado_academico="egresado", tipo_convocatoria="empleo")
        ReglaElegibilidad.objects.create(
            estado_academico="titulado", tipo_convocatoria="empleo", permitido=False
        )
        self.assertEqual(tipos_habilitados("egresado"), {"empleo"})
        self.assertEqual(estados_habilitados("empleo"), {"egresado"})
        self.assertEqual(sum(peso.peso for peso in pesos_transparencia()), 100)
        PesoTransparencia.objects.create(criterio="contacto", etiqueta="Contacto", peso=13)
        self.assertEqual([peso.peso for peso in pesos_transparencia()], [13])
        AdminAllowlist.objects.create(email="admin@example.invalid")
        self.assertTrue(admin_autorizado("ADMIN@example.invalid"))
        self.assertFalse(admin_autorizado(""))
