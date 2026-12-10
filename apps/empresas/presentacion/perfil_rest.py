"""Entrada de Empresas que comparte la validación de formularios con HTML."""

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from apps.usuarios.aplicacion.contratos import bloquear_registro_cuenta

from apps.empresas.forms import EditarEmpresaForm, EmpresaForm, ReclutadorForm
from apps.empresas.models import Empresa
from apps.empresas.services import registrar_empresa


IMAGENES = ("logo_img", "banner_img")
CAMPOS = (
    "razon_social", "nombre_comercial", "tipo", "ciiu", "telefono", "direccion", "web", "linkedin",
    "video_url", "descripcion",
)


def _proyectar(empresa):
    return {
        **{campo: getattr(empresa, campo) for campo in CAMPOS},
        "id": empresa.pk, "ruc": empresa.ruc, "logo_src": empresa.logo_src, "banner_src": empresa.banner_src,
        "estado": empresa.estado, "verificada": empresa.verificada, "puede_publicar": empresa.puede_publicar,
    }


def perfil_empresa(identificador):
    return _proyectar(Empresa.objects.select_related("reclutador").get(pk=identificador))


def _errores(form, prefijo=""):
    return {f"{prefijo}{campo}": list(mensajes) for campo, mensajes in form.errors.items()}


def _validar_campos(datos, permitidos, prefijo=""):
    externos = datos.keys() - set(permitidos)
    tipos = set(campo for campo, valor in datos.items() if not isinstance(valor, str))
    problemas = {
        f"{prefijo}{campo}": ["Este campo no se puede escribir."]
        for campo in externos
    }
    problemas.update({f"{prefijo}{campo}": ["Se requiere texto."] for campo in tipos - externos})
    if problemas:
        raise ValidationError(problemas)


def registrar(datos, cuenta, archivos):
    _validar_campos(datos, (*CAMPOS, "ruc"), "empresa.")
    _validar_campos(cuenta, ReclutadorForm.base_fields, "reclutador.")
    try:
        with transaction.atomic():
            bloquear_registro_cuenta(cuenta.get("username", "").strip())
            empresa = EmpresaForm(datos, archivos)
            reclutador = ReclutadorForm(cuenta)
            errores = {**_errores(empresa, "empresa."), **_errores(reclutador, "reclutador.")}
            if errores:
                raise ValidationError(errores)
            registrada = registrar_empresa(
                empresa=empresa.save(commit=False), reclutador=reclutador.save(commit=False),
                username=reclutador.cleaned_data["username"], password=reclutador.cleaned_data["password1"],
            )
            return _proyectar(registrada)
    except IntegrityError as error:
        if Empresa.objects.filter(ruc=datos.get("ruc", "").strip()).exists():
            raise ValidationError({"empresa.ruc": ["Ya existe una empresa con este RUC."]}) from error
        raise


@transaction.atomic
def editar(identificador, cambios, archivos):
    textos = {campo: valor for campo, valor in cambios.items() if campo not in IMAGENES}
    _validar_campos(textos, CAMPOS)
    quitar = {campo for campo in IMAGENES if campo in cambios}
    if any(cambios[campo] is not None or campo in archivos for campo in quitar):
        raise ValidationError({campo: ["Para quitar una imagen, envía null sin adjuntar otra."] for campo in quitar})
    empresa = Empresa.objects.select_for_update().get(pk=identificador)
    datos = {campo: getattr(empresa, campo) for campo in CAMPOS}
    datos.update(textos)
    datos.update({f"{campo}-clear": True for campo in quitar})
    anteriores = {campo: (getattr(empresa, campo).name, getattr(empresa, campo).storage) for campo in IMAGENES}
    form = EditarEmpresaForm(datos, archivos, instance=empresa)
    errores = _errores(form)
    if errores:
        raise ValidationError(errores)
    actualizada = form.save()
    for campo, (nombre, storage) in anteriores.items():
        if nombre and nombre != getattr(actualizada, campo).name:
            transaction.on_commit(lambda n=nombre, s=storage: s.delete(n), robust=True)
    return _proyectar(actualizada)
