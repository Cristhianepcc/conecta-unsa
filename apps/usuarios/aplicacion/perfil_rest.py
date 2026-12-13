"""Casos de uso y proyecciones propias de perfil para USR-02–08."""

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils.timezone import localdate

from apps.core.constants import ESTADOS_ACADEMICOS, TIPOS_CONVOCATORIA
from apps.integraciones.padron import consultar_dni, dni_valido
from apps.taxonomia.aplicacion.catalogo import carreras_por_ids

from apps.usuarios.aplicacion.preferencias import guardar_preferencias
from apps.usuarios.models import CREDENCIAL_TIPOS, FRECUENCIAS, Credencial, Perfil, PerfilTalento
from apps.usuarios.services import activar_credencial_publica, completitud_perfil, registrar_consentimiento, revocar_credencial_publica


class PerfilCompleto(ValueError):
    pass


def _credencial(credencial):
    return {
        "id": credencial.pk, "tipo": credencial.tipo, "detalle": credencial.detalle,
        "fuente": credencial.fuente, "visible_para_empresas": credencial.visible_para_empresas,
    }


def _visibilidad(talento):
    return {"activa": talento.cred_activa, "slug": talento.cred_slug}


def _proyectar(talento):
    return {
        "carrera_id": talento.carrera_id, "estado_academico": talento.estado_academico or None,
        "identidad_verificada": talento.identidad_verificada,
        "carreras_extra": list(talento.carreras_extra.order_by("carrera_id").values_list("carrera_id", flat=True))
        if talento.pk else [],
        "tipos_preferidos": talento.tipos_preferidos, "categorias_silenciadas": talento.categorias_silenciadas,
        "frecuencia": talento.frecuencia, "completitud": completitud_perfil(talento),
        "credenciales": [_credencial(c) for c in talento.credenciales.all()] if talento.pk else [],
        "credencial_publica": _visibilidad(talento),
    }


def perfil_propio(usuario_id):
    talento = PerfilTalento.objects.filter(usuario_id=usuario_id).first()
    return _proyectar(talento or PerfilTalento(usuario_id=usuario_id))


def _talento_bloqueado(usuario_id):
    return PerfilTalento.objects.select_for_update().get_or_create(usuario_id=usuario_id)[0]


def _carreras_activas(ids, campo):
    carreras = carreras_por_ids(ids)
    if any(pk not in carreras or not carreras[pk].activa for pk in ids):
        raise ValidationError({campo: ["Selecciona una carrera activa del catálogo."]})


def _validar_datos_completitud(consentimiento_datos, consentimiento_matching, dni, carrera_id, estado_academico):
    errores = {}
    if not consentimiento_datos:
        errores["consentimiento_datos"] = ["El consentimiento es obligatorio."]
    if not consentimiento_matching:
        errores["consentimiento_matching"] = ["El consentimiento es obligatorio."]
    if dni and not dni_valido(dni):
        errores["dni"] = ["El DNI debe tener 8 dígitos."]
    if errores:
        raise ValidationError(errores)
    if carrera_id is not None:
        _carreras_activas([carrera_id], "carrera_id")
    resultado = consultar_dni(dni) if dni else None
    if resultado is None:
        if carrera_id is None:
            errores["carrera_id"] = ["Selecciona una carrera activa o valida tu DNI."]
        if not estado_academico:
            errores["estado_academico"] = ["Selecciona un estado académico."]
        if errores:
            raise ValidationError(errores)
    return resultado


@transaction.atomic
def completar_perfil(usuario_id, *, consentimiento_datos, consentimiento_matching,
                     consentimiento_credencial_publica=False, dni="", carrera_id=None, estado_academico=None):
    perfil = Perfil.objects.select_for_update().get(user_id=usuario_id)
    if perfil.perfil_completo:
        raise PerfilCompleto
    resultado = _validar_datos_completitud(
        consentimiento_datos, consentimiento_matching, dni, carrera_id, estado_academico,
    )

    talento = _talento_bloqueado(usuario_id)
    talento.carrera_id = resultado.carrera_id if resultado else carrera_id
    talento.estado_academico = resultado.estado_academico if resultado else estado_academico
    talento.registrar_identidad(resultado is not None)
    talento.dni = dni
    talento.save(update_fields=("carrera_id", "estado_academico", "identidad_verificada",
                                "identidad_verificada_en", "dni", "actualizado_en"))
    registrar_consentimiento(perfil, matching=True)
    if consentimiento_credencial_publica:
        activar_credencial_publica(talento)
    perfil.perfil_completo = True
    perfil.save(update_fields=("perfil_completo",))
    return _proyectar(talento)


@transaction.atomic
def editar_preferencias(usuario_id, cambios):
    talento = _talento_bloqueado(usuario_id)
    carrera = cambios.get("carrera_id", talento.carrera_id)
    estado = cambios.get("estado_academico", talento.estado_academico)
    if talento.identidad_verificada:
        protegidos = {
            campo: ["El padrón verificó este campo y no se puede modificar."]
            for campo in ("carrera_id", "estado_academico")
            if campo in cambios and cambios[campo] != getattr(talento, campo)
        }
        if protegidos:
            raise ValidationError(protegidos)
    if "carrera_id" in cambios:
        _carreras_activas([carrera], "carrera_id")
    extras = cambios.get("carreras_extra")
    if extras is not None:
        _carreras_activas(extras, "carreras_extra")
    else:
        extras = list(talento.carreras_extra.values_list("carrera_id", flat=True))
    preferidos = cambios.get("tipos_preferidos", talento.tipos_preferidos)
    silenciados = cambios.get("categorias_silenciadas", talento.categorias_silenciadas)
    if set(preferidos) & set(silenciados):
        raise ValidationError({"categorias_silenciadas": ["Un tipo preferido no puede quedar silenciado."]})
    guardar_preferencias(
        talento.pk, carrera_id=carrera, estado_academico=estado, carreras_extra_ids=extras,
        frecuencia=cambios.get("frecuencia", talento.frecuencia),
        tipos_preferidos=list(dict.fromkeys(preferidos)), categorias_silenciadas=list(dict.fromkeys(silenciados)),
    )
    return perfil_propio(usuario_id)


@transaction.atomic
def agregar_credencial(usuario_id, campos):
    talento = _talento_bloqueado(usuario_id)
    return _credencial(Credencial.objects.create(perfil=talento, **campos))


@transaction.atomic
def eliminar_credencial(usuario_id, identificador):
    credencial = Credencial.objects.select_for_update().get(pk=identificador, perfil__usuario_id=usuario_id)
    if not credencial.editable:
        raise PermissionDenied
    credencial.delete()


@transaction.atomic
def cambiar_visibilidad(usuario_id, activa):
    talento = _talento_bloqueado(usuario_id)
    if activa:
        activar_credencial_publica(talento)
    else:
        revocar_credencial_publica(talento)
    return _visibilidad(talento)


def credencial_por_slug(slug):
    talento = PerfilTalento.objects.select_related("usuario").get(
        cred_slug=slug, cred_activa=True, usuario__is_active=True,
    )
    carrera = carreras_por_ids([talento.carrera_id]).get(talento.carrera_id)
    return {
        "slug": talento.cred_slug, "nombre": talento.usuario.get_full_name() or talento.usuario.username,
        "carrera": carrera.nombre if carrera else None, "estado_academico": talento.estado_academico or None,
        "actualizado_en": talento.actualizado_en, "codigo": talento.cred_slug.upper(),
        "emitida_en": localdate(talento.usuario.date_joined),
        "identidad_verificada": talento.identidad_verificada,
        "verificada_en": localdate(talento.identidad_verificada_en)
        if talento.identidad_verificada and talento.identidad_verificada_en else None,
        "credenciales": [
            {"tipo": logro.tipo, "detalle": logro.detalle, "fuente": logro.fuente,
             "anio": localdate(logro.creada_en).year}
            for logro in talento.credenciales.filter(visible_para_empresas=True)
        ],
    }
