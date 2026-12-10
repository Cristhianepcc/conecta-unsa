"""Adaptadores de registro y perfil de la propia empresa."""
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from apps.usuarios.decorators import empresa_required

from .forms import EditarEmpresaForm, EmpresaForm, ReclutadorForm
from .services import completitud_empresa, empresa_de, registrar_empresa

DASHBOARD_URL = "empresas:dashboard"


@empresa_required
@require_http_methods(["GET", "POST"])
def editar_perfil(request):
    """Edición del perfil público de la empresa (cierra el ciclo de la completitud)."""
    empresa = empresa_de(request.user)
    if empresa is None:
        return redirect(DASHBOARD_URL)

    if request.method == "POST":
        form = EditarEmpresaForm(request.POST, request.FILES, instance=empresa)
        if form.is_valid():
            form.save()
            messages.success(request, "Perfil de empresa actualizado.")
            return redirect(DASHBOARD_URL)
    else:
        form = EditarEmpresaForm(instance=empresa)
    return render(
        request,
        "empresas/editar_perfil.html",
        {"form": form, "empresa": empresa, "completitud": completitud_empresa(empresa)},
    )


@require_http_methods(["GET", "POST"])
def registro(request):
    """Auto-registro de empresa: bloque A (empresa) + bloque B (reclutador). CA-1/CA-7 (feature 03)."""
    if request.method == "POST":
        empresa_form = EmpresaForm(request.POST, request.FILES)
        reclutador_form = ReclutadorForm(request.POST)
        if empresa_form.is_valid() and reclutador_form.is_valid():
            registrar_empresa(
                empresa=empresa_form.save(commit=False),
                reclutador=reclutador_form.save(commit=False),
                username=reclutador_form.cleaned_data["username"],
                password=reclutador_form.cleaned_data["password1"],
            )
            # Estado de éxito contextual (Post/Redirect/Get): evita el banner global
            # desconectado del flujo y previene reenvío al refrescar.
            return redirect("empresas:registro_exito")
    else:
        empresa_form = EmpresaForm()
        reclutador_form = ReclutadorForm()

    return render(
        request,
        "empresas/registro.html",
        {"empresa_form": empresa_form, "reclutador_form": reclutador_form},
    )


@require_http_methods(["GET"])
def registro_exito(request):
    """Pantalla de confirmación posterior al registro de empresa (feedback en contexto)."""
    return render(request, "empresas/registro_exito.html")
