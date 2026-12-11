"""Composición del dashboard y editor de convocatorias de Empresa."""
from dataclasses import dataclass

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils.timezone import localdate
from django.views.decorators.http import require_http_methods

from apps.convocatorias.aplicacion.consultas import NoEncontrada, datos_panel_empresa
from apps.convocatorias.aplicacion.editor import contexto_editor, corregir_y_reenviar, enviar
from apps.convocatorias.presentacion.editor import campos_limpios, formulario_editor
from apps.empresas.aplicacion.contratos import empresa_de_reclutador, empresa_para_publicacion
from apps.matching.aplicacion.recomendaciones import alcances
from apps.usuarios.aplicacion.contratos import actor_autenticado
from apps.usuarios.decorators import empresa_required

DASHBOARD_URL = "empresas:dashboard"


@dataclass
class FilaPanel:
    ficha: object
    desglose_transparencia: list

    def __getattr__(self, nombre):
        return getattr(self.ficha, nombre)

    @property
    def dias_restantes(self):
        return self.ficha.dias_para_cierre

    @property
    def faltan_transp(self):
        return [item for item in self.desglose_transparencia if not item["presente"]]


def _metricas(datos):
    activas = set(datos["activas"])
    fichas = datos["convocatorias"]
    return {
        "activas": len(activas), "publicadas": datos["conteos"].get("publicada", 0),
        "total": len(fichas), "alcance": sum(alcances(c for c in fichas if c.id in activas).values()),
        **datos["interacciones"],
    }


def metricas_empresa(empresa_id):
    return _metricas(datos_panel_empresa(empresa_id, localdate()))


def contexto_dashboard(empresa):
    contexto = {"empresa": empresa}
    if empresa is None:
        return contexto
    contexto.update(puede_publicar=empresa.activa, completitud=empresa.completitud)
    if empresa.activa:
        datos = datos_panel_empresa(empresa.id, localdate())
        conteos = {"todas": len(datos["convocatorias"]), **datos["conteos"]}
        suma = 0
        agregado, filas = {}, []
        for ficha in datos["convocatorias"]:
            criterios = datos["desglose_transparencia"][ficha.id]
            filas.append(FilaPanel(ficha, criterios))
            suma += ficha.transparencia_pct
            for item in criterios:
                criterio = agregado.setdefault(item["criterio"], {
                    "etiqueta": item["etiqueta"], "puntos": item["puntos"], "cumplen": 0,
                })
                criterio["cumplen"] += item["presente"]
        contexto.update(
            metricas=_metricas(datos), convocatorias=filas, conteos=conteos,
            atencion=_resumen_atencion(filas),
            transparencia_resumen=_resumen_transparencia(filas, suma, agregado),
        )
    return contexto


@empresa_required
@require_http_methods(["GET"])
def dashboard(request):
    empresa = empresa_para_publicacion(empresa_de_reclutador(request.user.pk))
    return render(request, "empresas/dashboard.html", contexto_dashboard(empresa))


def _resumen_atencion(convs):
    observadas = [conv for conv in convs if conv.estado == "observada"]
    por_vencer = [
        conv
        for conv in convs
        if conv.estado == "publicada"
        and conv.dias_restantes is not None
        and 0 <= conv.dias_restantes <= 7
    ]
    return {
        "observadas": len(observadas),
        "obs_unica": observadas[0] if len(observadas) == 1 else None,
        "por_vencer": len(por_vencer),
    }


def _resumen_transparencia(convs, suma_pct, agg):
    if not convs:
        return None
    total = len(convs)
    criterios = sorted(
        agg.values(),
        key=lambda item: (item["cumplen"] / total, -item["puntos"]),
    )
    for item in criterios:
        item["total"] = total
        item["falta"] = total - item["cumplen"]
    return {
        "promedio": round(suma_pct / total),
        "total": total,
        "criterios": criterios[:4],
    }


def _editor(request, pk=None):
    actor = actor_autenticado(request.user.pk)
    try:
        contexto = contexto_editor(actor, pk)
    except NoEncontrada as error:
        raise Http404("Convocatoria inexistente") from error
    except PermissionError:
        messages.error(request, "Tu cuenta aún está en verificación: todavía no puedes publicar.")
        return redirect(DASHBOARD_URL)

    ficha = contexto["conv"]
    formulario = formulario_editor(request.POST if request.method == "POST" else None, ficha)
    if request.method == "POST" and formulario.is_valid():
        campos, carreras = campos_limpios(formulario)
        try:
            resultado = (
                enviar(actor, campos, carreras) if pk is None
                else corregir_y_reenviar(actor, pk, campos, carreras)
            )
        except NoEncontrada as error:
            raise Http404("Convocatoria inexistente") from error
        except PermissionError:
            messages.error(request, "Tu cuenta aún está en verificación: todavía no puedes publicar.")
            return redirect(DASHBOARD_URL)
        except ValidationError as error:
            for mensaje in error.messages:
                messages.error(request, mensaje)
        else:
            if not resultado.errores:
                if resultado.destino == "auto":
                    messages.success(request, "¡Convocatoria publicada automáticamente! (empresa verificada, 🟢)")
                else:
                    messages.success(request, "Convocatoria enviada a revisión.")
                if pk is not None:
                    messages.success(request, "Convocatoria actualizada y reenviada.")
                return redirect(DASHBOARD_URL)
            for error in resultado.errores:
                messages.error(request, error)
    contexto.update(form=formulario, observada=bool(ficha and ficha.estado == "observada"))
    plantilla = "empresas/publicar.html" if pk is None else "empresas/editar.html"
    return render(request, plantilla, contexto)


@empresa_required
@require_http_methods(["GET", "POST"])
def publicar(request):
    return _editor(request)


@empresa_required
@require_http_methods(["GET", "POST"])
def editar_convocatoria(request, pk):
    return _editor(request, pk)
