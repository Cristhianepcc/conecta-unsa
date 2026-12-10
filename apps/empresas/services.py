"""Lógica de empresas: registro, activación y guard de publicación."""

from django.db import transaction

from apps.usuarios.aplicacion.contratos import registrar_cuenta_reclutador

from .models import ESTADO_ACTIVA, ESTADO_RECHAZADA, Empresa, Reclutador


@transaction.atomic
def registrar_empresa(*, empresa: Empresa, reclutador: Reclutador, username: str,
                      password: str) -> Empresa:
    """Crea la cuenta del reclutador (rol=reclutador), la empresa (pendiente) y el vínculo.

    `empresa` y `reclutador` son instancias sin guardar (de los ModelForm).
    """
    usuario_id = registrar_cuenta_reclutador(username, reclutador.email, password)

    empresa.save()  # estado por defecto = pendiente (CA-1)

    reclutador.usuario_id = usuario_id
    reclutador.empresa = empresa
    reclutador.save()
    return empresa


def empresa_puede_publicar(empresa: Empresa) -> bool:
    """Guard reutilizable: solo una empresa activa publica convocatorias (CA-2)."""
    return empresa is not None and empresa.estado == ESTADO_ACTIVA


def activar_empresa(empresa: Empresa) -> None:
    empresa.estado = ESTADO_ACTIVA
    empresa.save(update_fields=["estado"])


def rechazar_empresa(empresa: Empresa) -> None:
    empresa.estado = ESTADO_RECHAZADA
    empresa.save(update_fields=["estado"])


def empresa_de(usuario) -> Empresa | None:
    """Empresa vinculada al reclutador autenticado (o None)."""
    reclutador = getattr(usuario, "reclutador", None)
    return reclutador.empresa if reclutador else None


def completitud_empresa(empresa: Empresa) -> dict:
    """Checklist de completitud del perfil público de la empresa.

    Devuelve {pct, items: [{label, ok}]} para el panel "Estado de tu empresa".
    """
    items = [
        {"label": "Descripción de la empresa", "ok": bool(empresa.descripcion.strip())},
        {"label": "Logo", "ok": bool(empresa.logo_img or empresa.logo_url.strip())},
        {"label": "Sitio web o LinkedIn", "ok": bool(empresa.web.strip() or empresa.linkedin.strip())},
        {"label": "Teléfono de contacto", "ok": bool(empresa.telefono.strip())},
        {"label": "Dirección", "ok": bool(empresa.direccion.strip())},
    ]
    completos = sum(1 for i in items if i["ok"])
    pct = round(completos / len(items) * 100) if items else 0
    return {"pct": pct, "items": items, "completos": completos, "total": len(items)}
