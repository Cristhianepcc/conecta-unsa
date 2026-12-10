"""Fichas y vínculos publicados por Empresas (C08)."""
from dataclasses import dataclass

from apps.empresas.models import Empresa, Reclutador
from apps.empresas.services import completitud_empresa


@dataclass(frozen=True)
class EmpresaFicha:
    id: int
    ruc: str
    razon_social: str
    nombre_comercial: str
    estado: str
    estado_nombre: str
    activa: bool
    verificada: bool
    es_referencial: bool
    logo_src: str
    banner_src: str
    web: str
    linkedin: str
    completitud: dict

    @property
    def puede_publicar(self):
        return self.activa

    def __str__(self) -> str:
        return self.nombre_comercial or self.razon_social

    def get_estado_display(self) -> str:
        return self.estado_nombre


def _ficha(empresa):
    return EmpresaFicha(
        id=empresa.pk, ruc=empresa.ruc, razon_social=empresa.razon_social,
        nombre_comercial=empresa.nombre_comercial, estado=empresa.estado,
        estado_nombre=empresa.get_estado_display(), activa=empresa.puede_publicar,
        verificada=empresa.verificada, es_referencial=empresa.es_referencial,
        logo_src=empresa.logo_src, banner_src=empresa.banner_src,
        web=empresa.web, linkedin=empresa.linkedin, completitud=completitud_empresa(empresa),
    )


def empresa_de_reclutador(usuario_id: int) -> int | None:
    return Reclutador.objects.filter(usuario_id=usuario_id).values_list("empresa_id", flat=True).first()


def fichas_empresa(ids) -> dict[int, EmpresaFicha]:
    return {empresa.pk: _ficha(empresa) for empresa in
            Empresa.objects.filter(pk__in=ids).select_related("reclutador")}


def empresa_para_publicacion(empresa_id: int) -> EmpresaFicha | None:
    return fichas_empresa([empresa_id]).get(empresa_id)


def reclutador_de_empresa(empresa_id: int) -> int | None:
    return Reclutador.objects.filter(empresa_id=empresa_id).values_list("usuario_id", flat=True).first()


def buscar_empresa_ids(termino: str) -> tuple[int, ...]:
    from django.db.models import Q

    return tuple(Empresa.objects.filter(
        Q(razon_social__icontains=termino) | Q(nombre_comercial__icontains=termino)
    ).values_list("id", flat=True))


def opciones_empresa():
    return tuple((empresa.pk, str(empresa)) for empresa in Empresa.objects.all())
