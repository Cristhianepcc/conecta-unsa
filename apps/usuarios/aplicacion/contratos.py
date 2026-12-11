"""Identidad y proyecciones públicas de talento (C05–C07)."""
from dataclasses import dataclass
from typing import Literal

from django.contrib.auth import get_user_model
from django.db import connection, transaction
from django.db.models import Count

from apps.taxonomia.aplicacion.catalogo import carreras_por_ids

from apps.usuarios.models import Perfil, PerfilTalento, ROL_RECLUTADOR
from apps.usuarios.services import resolver_rol


@dataclass(frozen=True)
class Actor:
    usuario_id: int
    rol: str
    perfil_completo: bool


@dataclass(frozen=True)
class CredencialMatching:
    tipo: str
    detalle: str
    fuente: str
    tipo_nombre: str


@dataclass(frozen=True)
class PerfilMatching:
    carrera_id: int | None
    carrera_nombre: str
    carreras_extra_ids: frozenset[int]
    estado_academico: str
    tipos_preferidos: frozenset[str]
    categorias_silenciadas: frozenset[str]
    credenciales: tuple[CredencialMatching, ...]


@dataclass(frozen=True)
class Destinatario:
    usuario_id: int
    correo: str = ""
    frecuencia: str = ""
    first_name: str = ""


def bloquear_registro_cuenta(username: str) -> None:
    """Serializa la comprobación de unicidad sin distinguir mayúsculas en PostgreSQL."""
    if connection.vendor == "postgresql":
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(UPPER(%s), 19))", [username])


def asignar_rol_reclutador(usuario_id: int) -> None:
    Perfil.objects.update_or_create(user_id=usuario_id, defaults={"rol": ROL_RECLUTADOR})


@transaction.atomic
def registrar_cuenta_reclutador(username: str, correo: str, clave: str) -> int:
    usuario = get_user_model().objects.create_user(username=username, email=correo or "", password=clave)
    asignar_rol_reclutador(usuario.pk)
    return usuario.pk


def actor_autenticado(usuario_id: int) -> Actor | None:
    fila = Perfil.objects.filter(user_id=usuario_id, user__is_active=True).values_list(
        "user_id", "rol", "perfil_completo"
    ).first()
    return Actor(*fila) if fila else None


def perfil_matching(usuario_id: int) -> PerfilMatching | None:
    perfil = (PerfilTalento.objects.filter(usuario_id=usuario_id)
              .prefetch_related("credenciales", "carreras_extra").first())
    if perfil is None:
        return None
    carrera = carreras_por_ids([perfil.carrera_id]).get(perfil.carrera_id)
    return PerfilMatching(
        carrera_id=perfil.carrera_id, carrera_nombre=carrera.nombre if carrera else "",
        carreras_extra_ids=frozenset(vinculo.carrera_id for vinculo in perfil.carreras_extra.all()),
        estado_academico=perfil.estado_academico,
        tipos_preferidos=frozenset(perfil.tipos_preferidos or []),
        categorias_silenciadas=frozenset(perfil.categorias_silenciadas or []),
        credenciales=tuple(
            CredencialMatching(credencial.tipo, credencial.detalle, credencial.fuente, credencial.get_tipo_display())
            for credencial in perfil.credenciales.all()
        ),
    )


def contar_talentos(carreras_principales_ids, estados) -> int:
    return sum(talentos_por_carrera_y_estado(carreras_principales_ids, estados).values())


def talentos_por_carrera_y_estado(carreras_principales_ids, estados) -> dict[tuple[int, str], int]:
    conteos = (
        PerfilTalento.objects.filter(
            carrera_id__in=carreras_principales_ids, estado_academico__in=estados,
        ).order_by()
        .values("carrera_id", "estado_academico")
        .annotate(total=Count("pk"))
        .values_list("carrera_id", "estado_academico", "total")
    )
    return {(carrera_id, estado): total for carrera_id, estado, total in conteos}


def destinatarios_con_talento(proposito: Literal["resumen", "comunicado"]) -> tuple[Destinatario, ...]:
    perfiles = PerfilTalento.objects.all()
    if proposito == "comunicado":
        return tuple(Destinatario(uid) for uid in perfiles.values_list("usuario_id", flat=True))
    if proposito != "resumen":
        raise ValueError("Propósito de notificación desconocido")
    return tuple(Destinatario(*fila) for fila in perfiles.values_list("usuario_id", "usuario__email", "frecuencia", "usuario__first_name"))


def destinatario_con_talento(usuario_id: int) -> Destinatario | None:
    fila = PerfilTalento.objects.filter(usuario_id=usuario_id).values_list(
        "usuario_id", "usuario__email", "frecuencia", "usuario__first_name"
    ).first()
    return Destinatario(*fila) if fila else None

@dataclass(frozen=True)
class ActorREST(Actor):
    destino: str
    nombre_visible: str


def actor_rest(usuario_id: int) -> ActorREST | None:
    """Resuelve el rol desde la cuenta y la configuración actual en cada entrada REST."""
    usuario = get_user_model().objects.filter(pk=usuario_id, is_active=True).first()
    if usuario is None:
        return None
    rol = resolver_rol(usuario)
    completo = usuario.perfil.perfil_completo
    if rol == "admin":
        destino = "panel-admin"
    elif rol == "reclutador":
        destino = "dashboard-empresa"
    else:
        destino = "dashboard-egresado" if completo else "completar-perfil"
    nombre = usuario.get_full_name() or usuario.email or usuario.username
    return ActorREST(usuario_id, rol, completo, destino, nombre)
