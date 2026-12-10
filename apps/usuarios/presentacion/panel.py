"""Adaptador de lectura del perfil para el dashboard de talento."""

from dataclasses import dataclass

from apps.usuarios.services import completitud_perfil
from apps.usuarios.models import PerfilTalento


@dataclass(frozen=True)
class PerfilPanel:
    carrera_id: int | None
    estado_academico: str
    cred_activa: bool
    completitud: dict


def perfil_panel(usuario_id: int) -> PerfilPanel:
    perfil, _ = PerfilTalento.objects.get_or_create(usuario_id=usuario_id)
    return PerfilPanel(
        perfil.carrera_id, perfil.get_estado_academico_display(), perfil.cred_activa,
        completitud_perfil(perfil),
    )
