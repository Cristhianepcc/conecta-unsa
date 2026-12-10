"""Tests de la feature 08-notificaciones (criterios EARS)."""

from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from apps.core import constants
from apps.convocatorias.models import ESTADO_PUBLICADA, Convocatoria
from apps.empresas.models import ESTADO_ACTIVA, Empresa
from apps.taxonomia.models import Carrera
from apps.usuarios.models import PerfilTalento

from .aplicacion import avisos, resumenes
from .models import ConvocatoriaEnviada, Notificacion, ResumenSemanalLog, TIPO_OBSERVADA

User = get_user_model()


class BaseNotif(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_config")
        call_command("seed_taxonomia")
        call_command("seed_elegibilidad")
        cls.empresa = Empresa.objects.create(
            ruc="20800000001", razon_social="Notif SAC", estado=ESTADO_ACTIVA
        )
        cls.sistemas = Carrera.objects.get(nombre="Ingeniería de Sistemas")

    def _conv(self, tipo=constants.TIPO_EMPLEO, titulo="Empleo", carreras=None):
        conv = Convocatoria.objects.create(
            empresa=self.empresa, tipo=tipo, titulo=titulo, estado=ESTADO_PUBLICADA,
            fecha_limite=date.today() + timedelta(days=20), transparencia_pct=80,
        )
        conv.reemplazar_carreras_objetivo(carrera.pk for carrera in carreras or [self.sistemas])
        return conv

    def _egresado(self, username="egre", carrera=None, estado="egresado", frecuencia="semanal"):
        user = User.objects.create_user(
            username, email=f"{username}@gmail.com", password="x", first_name="Ana"
        )
        talento, _ = PerfilTalento.objects.get_or_create(usuario=user)
        talento.carrera_id = (carrera or self.sistemas).pk
        talento.estado_academico = estado
        talento.frecuencia = frecuencia
        talento.save()
        return user


class ResumenTests(BaseNotif):
    def test_ca1_ca2__un_solo_correo_con_pertinentes(self):
        """CA-1/CA-2: un único correo por egresado con sus convocatorias pertinentes."""
        self._conv(titulo="Empleo A")
        self._conv(titulo="Empleo B")
        user = self._egresado()
        mail.outbox = []
        enviado = resumenes.enviar_resumen_a(user.pk)
        self.assertTrue(enviado)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [user.email])
        self.assertIn("Empleo A", mail.outbox[0].body)
        self.assertIn("Hola Ana", mail.outbox[0].body)

    def test_ca3__sin_novedades_no_envia(self):
        """CA-3: sin convocatorias nuevas, no se envía correo."""
        self._conv(titulo="Empleo A")
        user = self._egresado()
        self.assertTrue(resumenes.enviar_resumen_a(user.pk))  # primera vez sí
        mail.outbox = []
        self.assertFalse(resumenes.enviar_resumen_a(user.pk))  # ya las recibió → no reenvía
        self.assertEqual(len(mail.outbox), 0)

    def test_ca4__respeta_silenciadas(self):
        """CA-4: respeta las categorías silenciadas del perfil."""
        self._conv(tipo=constants.TIPO_VOLUNTARIADO, titulo="Voluntariado X")
        user = self._egresado()
        user.perfil_talento.categorias_silenciadas = [constants.TIPO_VOLUNTARIADO]
        user.perfil_talento.save()
        convs = resumenes.construir_resumen(user.pk)
        self.assertEqual(convs, [])

    def test_ca4__frecuencia_ninguna_no_envia(self):
        self._conv(titulo="Empleo A")
        user = self._egresado(frecuencia="ninguna")
        self.assertFalse(resumenes.enviar_resumen_a(user.pk))

    def test_ca6__registra_log(self):
        """CA-6: cada envío se registra para auditoría."""
        convocatoria = self._conv(titulo="Empleo A")
        user = self._egresado()
        resumenes.enviar_resumen_a(user.pk)
        self.assertEqual(ResumenSemanalLog.objects.filter(usuario=user).count(), 1)
        log = ResumenSemanalLog.objects.get(usuario=user)
        self.assertEqual(list(log.envios.values_list("convocatoria_id", flat=True)), [convocatoria.pk])
        convocatoria.delete()
        self.assertTrue(ResumenSemanalLog.objects.filter(pk=log.pk).exists())
        self.assertFalse(ConvocatoriaEnviada.objects.filter(resumen=log).exists())

    def test__comando_enviar_resumenes(self):
        self._conv(titulo="Empleo A")
        self._egresado()
        mail.outbox = []
        call_command("enviar_resumenes")
        self.assertEqual(len(mail.outbox), 1)


class InAppTests(BaseNotif):
    def test_seed_notificaciones_cubre_perfiles_demo(self):
        User.objects.create_user("demo_egresado", email="demo.egresado@unsa.edu.pe")
        User.objects.create_user("demo_empresa", email="demo.empresa@unsa.edu.pe")
        User.objects.create_user("demo_admin", email="demo.admin@unsa.edu.pe")

        call_command("seed_notificaciones")

        self.assertGreater(Notificacion.objects.count(), 0)

    def test_lista_rechaza_post(self):
        user = self._egresado()
        self.client.force_login(user)
        resp = self.client.post(reverse("notificaciones:lista"))
        self.assertEqual(resp.status_code, 405)

    def test_ca5__evento_crea_notificacion_inapp(self):
        """CA-5: un evento relevante crea una notificación in-app."""
        user = self._egresado()
        avisos.notificar(user.pk, "Nueva convocatoria para ti", tipo="nueva_pertinente")
        self.assertEqual(Notificacion.objects.filter(usuario=user, leido=False).count(), 1)
        self.assertEqual(avisos.no_leidas(user.pk), 1)

    def test_ca5__observacion_notifica_a_empresa(self):
        """CA-5/CA-6 (06): observar una convocatoria notifica al reclutador."""
        from apps.empresas.models import Reclutador
        from apps.usuarios.aplicacion.contratos import Actor
        from conecta_unsa.composicion.moderacion import revisar
        from apps.convocatorias.models import ESTADO_PENDIENTE

        recl_user = User.objects.create_user("recl", email="recl@x.pe", password="x")
        Reclutador.objects.create(
            usuario=recl_user, empresa=self.empresa, nombres="R", ap_paterno="X"
        )
        conv = self._conv(titulo="Para observar")
        conv.estado = ESTADO_PENDIENTE
        conv.save()
        revisar(Actor(recl_user.pk, "admin", True), conv.pk, "observar", "Corrige la banda salarial.")
        self.assertTrue(
            Notificacion.objects.filter(usuario=recl_user, tipo=TIPO_OBSERVADA).exists()
        )

    def test__marca_leidas_al_abrir(self):
        user = self._egresado()
        avisos.notificar(user.pk, "Aviso")
        self.client.force_login(user)
        self.client.get("/notificaciones/")
        self.assertEqual(avisos.no_leidas(user.pk), 0)


class MensajesInstitucionalesTests(BaseNotif):
    """Bandeja institucional: canal dedicado a comunicados oficiales (P1)."""

    def _egresado(self, username="eg", estado="egresado"):
        user = User.objects.create_user(username, email=f"{username}@gmail.com", password="x")
        talento, _ = PerfilTalento.objects.get_or_create(usuario=user)
        talento.carrera_id = self.sistemas.pk
        talento.estado_academico = estado
        talento.save()
        return user

    def test__solo_muestra_los_institucionales(self):
        """La bandeja institucional solo lista mensajes de tipo general; ignora operativos."""
        user = self._egresado()
        avisos.notificar(user.pk, "Comunicado oficial UNSA", tipo="general")
        avisos.notificar(user.pk, "Nueva convocatoria para ti", tipo="nueva_pertinente")
        self.client.force_login(user)
        resp = self.client.get("/notificaciones/institucionales/")
        self.assertEqual(resp.status_code, 200)
        # La bandeja solo contiene comunicados (tipo general); ignora los operativos.
        mensajes = resp.context["mensajes"]
        self.assertEqual([m.mensaje for m in mensajes], ["Comunicado oficial UNSA"])

    def test__abrir_marca_leidos_los_institucionales(self):
        """Al abrir la bandeja, los comunicados quedan marcados como leídos."""
        user = self._egresado()
        avisos.notificar(user.pk, "Comunicado oficial UNSA", tipo="general")
        self.client.force_login(user)
        self.client.get("/notificaciones/institucionales/")
        self.assertEqual(
            Notificacion.objects.filter(usuario=user, tipo="general", leido=False).count(), 0
        )


class BuzonContratoTests(BaseNotif):
    def test_marcado_se_limita_al_usuario_y_a_los_ids(self):
        actor = self._egresado("actor")
        otro = self._egresado("otro")
        aviso = avisos.notificar(actor.pk, "Comunicado")
        ajeno = avisos.notificar(otro.pk, "Ajeno")
        operativo = avisos.notificar(actor.pk, "Operativo", tipo="nueva_pertinente")

        buzon = avisos.buzon(actor.pk, "institucional", 5)
        self.assertEqual([item.id for item in buzon.items], [aviso])
        self.assertEqual(buzon.sin_leer, 1)
        self.assertEqual(avisos.marcar_leidas(actor.pk, []), 0)
        self.assertEqual(avisos.marcar_leidas(actor.pk, [aviso, ajeno]), 1)
        avisos_pendientes = Notificacion.objects.filter(leido=False).values_list("id", flat=True)
        self.assertCountEqual(avisos_pendientes, [operativo, ajeno])
