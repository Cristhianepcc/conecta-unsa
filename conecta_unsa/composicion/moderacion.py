"""Coordina las dos escrituras de moderación dentro del mismo PostgreSQL."""
from django.db import transaction

from apps.convocatorias.aplicacion.moderacion import decidir_revision
from apps.empresas.aplicacion.contratos import reclutador_de_empresa
from apps.notificaciones.aplicacion.avisos import crear_aviso_observacion


@transaction.atomic
def revisar(actor, convocatoria_id, accion, comentario=""):
    resultado = decidir_revision(actor, convocatoria_id, accion, comentario)
    observacion = resultado["observacion"]
    if observacion:
        destinatario = reclutador_de_empresa(observacion["empresa_id"])
        if destinatario is not None:
            crear_aviso_observacion(
                destinatario, observacion["convocatoria_id"],
                observacion["titulo"], observacion["comentario"],
            )
    return resultado
