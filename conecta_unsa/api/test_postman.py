"""Ejecuta las colecciones versionadas contra Django y la base aislada de pytest."""

import json
import os
import subprocess
from datetime import timedelta
from pathlib import Path
from secrets import token_urlsafe
from tempfile import TemporaryDirectory
from unittest import skipUnless

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client, LiveServerTestCase
from django.utils import timezone

from apps.convocatorias.models import Convocatoria, InteraccionConvocatoria
from apps.core.models import AdminAllowlist
from apps.empresas.models import Empresa, Reclutador
from apps.notificaciones.models import Notificacion
from apps.taxonomia.models import Carrera, GrupoAfin
from apps.usuarios.infraestructura.jwt import emitir, renovar
from apps.usuarios.models import Credencial, PerfilTalento

from .test_autenticacion import sesion_social


NEWMAN = os.getenv("NEWMAN_CLI")
POSTMAN = settings.BASE_DIR / "docs" / "postman"
USUARIO = get_user_model()


@skipUnless(NEWMAN, "Define NEWMAN_CLI para ejecutar la aceptación BDD con PostgreSQL.")
class PostmanTests(LiveServerTestCase):
    def preparar(self):
        call_command("seed_taxonomia", verbosity=0)
        call_command("seed_config", verbosity=0)
        call_command("seed_elegibilidad", verbosity=0)
        activa = Carrera.objects.get(nombre="Ingeniería Industrial")
        inactiva = Carrera.objects.exclude(pk=activa.pk).filter(activa=True).first()
        inactiva.activa = False
        inactiva.save(update_fields=["activa"])
        grupo = GrupoAfin.objects.first()
        grupo.carreras.add(activa, inactiva)

        clave = token_urlsafe(24)
        talento = USUARIO.objects.create_user("talento_bdd", email="talento.bdd@unsa.edu.pe",
                                             first_name="Talento", last_name="BDD")
        talento.perfil.perfil_completo = True
        talento.perfil.save(update_fields=["perfil_completo"])
        perfil = PerfilTalento.objects.create(
            usuario=talento, carrera_id=activa.pk, estado_academico="egresado", cred_slug="talento-bdd",
        )
        otro = USUARIO.objects.create_user("otro_bdd")
        perfil_otro = PerfilTalento.objects.create(
            usuario=otro, carrera_id=activa.pk, estado_academico="egresado", cred_slug="publico-bdd", cred_activa=True,
        )
        perfil_revocado = PerfilTalento.objects.create(
            usuario=USUARIO.objects.create_user("revocado_bdd"), cred_slug="revocado-bdd", cred_activa=False,
        )
        admin = USUARIO.objects.create_user("admin_bdd", email="admin.bdd@unsa.edu.pe")
        AdminAllowlist.objects.create(email=admin.email)
        nuevo = USUARIO.objects.create_user("nuevo_bdd")
        incompleto = USUARIO.objects.create_user("incompleto_bdd")

        def empresa(numero, estado="activa"):
            usuario = USUARIO.objects.create_user(f"empresa_bdd_{numero}", password=clave)
            usuario.perfil.rol = "reclutador"
            usuario.perfil.save(update_fields=["rol"])
            organizacion = Empresa.objects.create(
                ruc=f"2090000{numero:04d}", razon_social=f"Empresa BDD {numero}", estado=estado,
            )
            Reclutador.objects.create(usuario=usuario, empresa=organizacion, nombres="Equipo", ap_paterno="BDD")
            return usuario, organizacion

        reclutador, propia = empresa(1)
        pendiente, _ = empresa(2, "pendiente")
        verificado, _ = empresa(3)
        _, ajena = empresa(4)
        _, empresa_lote = empresa(5)
        _, empresa_observar = empresa(6)

        hoy = timezone.localdate()
        fecha = hoy + timedelta(days=25)
        destino = "https://example.invalid/postular-bdd"

        def convocatoria(organizacion, titulo, **cambios):
            campos = {
                "empresa_id": organizacion.pk, "titulo": titulo, "tipo": "empleo", "estado": "publicada",
                "descripcion": "Descripción sintética de responsabilidades, requisitos y forma de postulación a la convocatoria.",
                "modalidad": "hibrido", "ubicacion": "Arequipa", "duracion_estimada": "6 meses",
                "fecha_limite": fecha, "medio_postulacion": destino, "email_contacto": "empleo@example.invalid",
                "regimen": "Privado de prueba", "no_discriminacion": True, "transparencia_pct": 82,
            }
            campos.update(cambios)
            conv = Convocatoria.objects.create(**campos)
            conv.reemplazar_carreras_objetivo((activa.pk,))
            return conv

        publicada = convocatoria(propia, "Analista de ingeniería BDD")
        guardada_ajena = convocatoria(ajena, "Segunda oportunidad elegible", transparencia_pct=66)
        vencida = convocatoria(ajena, "Oportunidad vencida", fecha_limite=hoy - timedelta(days=1))
        no_elegible = convocatoria(ajena, "Prácticas para estudiantes", tipo="practica_preprofesional")
        observada = convocatoria(propia, "Corrección del puesto de apoyo", estado="observada", transparencia_pct=44,
                                  comentario_revision="Agrega información sobre el puesto.")
        conv_pendiente = convocatoria(ajena, "Pendiente en bandeja BDD", estado="pendiente")
        observar = convocatoria(empresa_observar, "Observar por documentación", estado="pendiente")
        caducada = convocatoria(ajena, "Histórica caducada", estado="caducada")
        lote_limpia = convocatoria(empresa_lote, "Validación para aprobación en lote", estado="pendiente")
        lote_alerta = convocatoria(ajena, "Registro sin descripción", estado="pendiente", descripcion="", transparencia_pct=30)
        InteraccionConvocatoria.objects.bulk_create([
            InteraccionConvocatoria(usuario=talento, convocatoria=publicada, tipo="guardada"),
            InteraccionConvocatoria(usuario=talento, convocatoria=publicada, tipo="vista"),
            InteraccionConvocatoria(usuario=otro, convocatoria=guardada_ajena, tipo="guardada"),
            InteraccionConvocatoria(usuario=talento, convocatoria=caducada, tipo="guardada"),
            InteraccionConvocatoria(usuario=talento, convocatoria=caducada, tipo="vista"),
        ])

        cred_propia = Credencial.objects.create(perfil=perfil, tipo="taller", detalle="Taller autodeclarado inicial")
        cred_verificada = Credencial.objects.create(perfil=perfil, tipo="idioma", fuente="verificado")
        cred_ajena = Credencial.objects.create(
            perfil=perfil_otro, tipo="taller", detalle="Taller público de prueba", visible_para_empresas=True,
        )
        Credencial.objects.create(perfil=perfil_otro, tipo="taller", detalle="Taller privado de prueba")
        not_propia = Notificacion.objects.create(usuario=talento, tipo="nueva_pertinente", mensaje="Oportunidad de prueba")
        not_institucional = Notificacion.objects.create(usuario=talento, tipo="general", mensaje="Comunicado BDD")
        not_ajena = Notificacion.objects.create(usuario=otro, tipo="general", mensaje="Comunicado para otro perfil")

        institucional, _ = sesion_social(talento)
        legacy = Client()
        legacy.force_login(talento)

        def access(usuario):
            return emitir(usuario)["access"]

        rotado = emitir(talento)["refresh"]
        renovar(rotado)
        return {
            "base_url": self.live_server_url, "carrera_activa_id": activa.pk, "carrera_inactiva_id": inactiva.pk,
            "conv_ajena_id": guardada_ajena.pk, "conv_caducada_id": caducada.pk, "conv_destino": destino,
            "conv_elegible_id": publicada.pk, "conv_guardada_ajena_id": guardada_ajena.pk, "conv_guardada_id": publicada.pk,
            "conv_lote_alerta_id": lote_alerta.pk, "conv_lote_limpia_id": lote_limpia.pk,
            "conv_no_elegible_id": no_elegible.pk, "conv_observada_id": observada.pk, "conv_observar_id": observar.pk,
            "conv_pendiente_busqueda": conv_pendiente.titulo, "conv_pendiente_id": conv_pendiente.pk,
            "conv_publicada_id": publicada.pk, "conv_vencida_id": vencida.pk, "conv_visitada_id": publicada.pk,
            "credencial_ajena_id": cred_ajena.pk, "credencial_propia_id": cred_propia.pk,
            "credencial_propia_slug": perfil.cred_slug, "credencial_publica_slug": perfil_otro.cred_slug,
            "credencial_revocada_slug": perfil_revocado.cred_slug, "credencial_verificada_id": cred_verificada.pk,
            "django_institucional_session_id": institucional.cookies[settings.SESSION_COOKIE_NAME].value,
            "django_institucional_csrf": institucional.cookies[settings.CSRF_COOKIE_NAME].value,
            "django_session_id": legacy.cookies[settings.SESSION_COOKIE_NAME].value, "dni_validado": "12345678",
            "empresa_propia_id": propia.pk, "fecha_limite": fecha.isoformat(), "not_ajena_id": not_ajena.pk,
            "not_institucional_id": not_institucional.pk, "not_propia_id": not_propia.pk,
            "password_registro": token_urlsafe(24), "reclutador_nuevo": "nueva_empresa_bdd",
            "reclutador_password": clave, "reclutador_usuario": reclutador.username,
            "refresh_cierre": emitir(talento)["refresh"], "refresh_renovacion": emitir(talento)["refresh"],
            "refresh_rotado": rotado, "ruc_nuevo": "20999999888", "token_admin": access(admin),
            "token_egresado": access(talento), "token_perfil_incompleto": access(incompleto),
            "token_perfil_nuevo": access(nuevo), "token_reclutador": access(reclutador),
            "token_reclutador_pendiente": access(pendiente), "token_reclutador_verificado": access(verificado),
        }

    def test_colecciones_bdd(self):
        ambiente = json.loads((POSTMAN / "desarrollo-local.postman_environment.json").read_text(encoding="utf-8"))
        variables = self.preparar()
        for valor in ambiente["values"]:
            if valor["key"] in variables:
                valor["value"] = str(variables[valor["key"]])
        sin_valor = [valor["key"] for valor in ambiente["values"] if not valor.get("value")]
        self.assertEqual(sin_valor, [])
        casos, errores = [], []
        with TemporaryDirectory() as directorio:
            ruta = Path(directorio)
            entorno = ruta / "entorno.json"
            entorno.write_text(json.dumps(ambiente), encoding="utf-8")
            colecciones = sorted(POSTMAN.glob("*.postman_collection.json"))
            self.assertEqual(len(colecciones), 8)
            for coleccion in colecciones:
                reporte = ruta / f"{coleccion.name}-run.json"
                ejecucion = subprocess.run(
                    ["node", NEWMAN, "run", str(coleccion), "-e", str(entorno),
                     "-r", "json", "--reporter-json-export", str(reporte), "--timeout-request", "15000"],
                    capture_output=True, timeout=120, check=False,
                )
                self.assertTrue(reporte.exists(), f"Newman no emitió reporte para {coleccion.name}.")
                run = json.loads(reporte.read_text(encoding="utf-8"))["run"]
                for caso in run["executions"]:
                    aserciones = caso.get("assertions", [])
                    fallidas = [a["assertion"] for a in aserciones if a.get("error")]
                    http = caso.get("response", {}).get("code")
                    casos.append({
                        "coleccion": coleccion.name.split(".")[0],
                        "escenario": caso["item"]["name"],
                        "http": http,
                        "aserciones": len(aserciones),
                        "aprobado": bool(http and aserciones) and not fallidas,
                        "fallos": fallidas,
                    })
                if ejecucion.returncode != 0:
                    errores.append(coleccion.name)
        salida = os.getenv("NEWMAN_RESUMEN")
        if salida:
            Path(salida).write_text(json.dumps(casos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        self.assertEqual(len(casos), 78)
        self.assertEqual(sum(caso["escenario"].startswith("[INT-LEG]") for caso in casos), 5)
        self.assertEqual(errores, [], [caso for caso in casos if not caso["aprobado"]])
        self.assertTrue(all(caso["aprobado"] for caso in casos), [caso for caso in casos if not caso["aprobado"]])
