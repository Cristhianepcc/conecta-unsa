"""Comprueba el Context Map en los imports y el esquema ORM actual."""

import ast
from graphlib import CycleError, TopologicalSorter
from importlib.util import resolve_name
from pathlib import Path

from django.apps import apps as django_apps


RAIZ = Path(__file__).resolve().parents[1]
DEPENDENCIAS = {
    "core": set(),
    "taxonomia": set(),
    "usuarios": {"core", "taxonomia", "integraciones"},
    "empresas": {"usuarios"},
    "convocatorias": {"core", "taxonomia", "empresas"},
    "matching": {"core", "usuarios", "convocatorias"},
    "notificaciones": {"usuarios", "matching"},
    "integraciones": {"taxonomia"},
}

# Los adaptadores de Django quedan fuera del grafo de dependencias de negocio.
PRESENTACION = {
    "apps/core/views.py": {
        "apps.convocatorias.aplicacion", "apps.usuarios.aplicacion", "apps.usuarios.decorators",
    },
    "apps/convocatorias/views.py": {"apps.usuarios.aplicacion.contratos"},
    "apps/empresas/views.py": {"apps.usuarios.decorators"},
    "apps/notificaciones/admin.py": {"apps.convocatorias.aplicacion.consultas"},
}
ENTRADAS_COMPOSICION = {
    "apps/convocatorias/urls.py",
    "apps/core/management/commands/seed_demo.py",
    "apps/core/views.py",
    "apps/empresas/urls.py",
    "apps/notificaciones/management/commands/seed_notificaciones.py",
    "apps/usuarios/urls.py",
}
SEMILLAS_COMPUESTAS = {
    "conecta_unsa/composicion/semillas_demo.py",
    "conecta_unsa/composicion/semillas_notificaciones.py",
}
ADAPTADORES_COMPOSICION = {
    "apps.convocatorias.presentacion.editor",
    "apps.usuarios.decorators",
    "apps.usuarios.presentacion.panel",
}


def es_entrada(modulo, entrada):
    return modulo == entrada or modulo.startswith(f"{entrada}.")


def contrato(modulo, proveedor):
    return (
        es_entrada(modulo, f"apps.{proveedor}.aplicacion")
        or modulo in {"apps.core.constants", "apps.integraciones.padron"}
    )


def imports(archivo):
    archivo_relativo = archivo.relative_to(RAIZ)
    paquete = ".".join(archivo_relativo.parts[:-1])
    for nodo in ast.walk(ast.parse(archivo.read_text(encoding="utf-8"))):
        if isinstance(nodo, ast.Import):
            yield from ((nombre.name, nodo.lineno) for nombre in nodo.names)
        elif isinstance(nodo, ast.ImportFrom):
            modulo = nodo.module or ""
            if nodo.level:
                modulo = resolve_name("." * nodo.level + modulo, paquete)
            if modulo == "apps" or modulo.count(".") == 1 and modulo.startswith("apps."):
                yield from ((f"{modulo}.{nombre.name}", nodo.lineno) for nombre in nodo.names)
            else:
                yield modulo, nodo.lineno


def archivos_python(directorio):
    for archivo in directorio.rglob("*.py"):
        if "migrations" in archivo.parts or archivo.name == "tests.py" or archivo.name.startswith("test_"):
            continue
        yield archivo


def test_fronteras_y_ciclos_del_context_map():
    grafo = {contexto: set() for contexto in DEPENDENCIAS}
    infracciones = []
    for archivo in archivos_python(RAIZ / "apps"):
        ruta = archivo.relative_to(RAIZ)
        consumidor = ruta.parts[1]
        if consumidor not in DEPENDENCIAS:
            continue
        for modulo, linea in imports(archivo):
            if es_entrada(modulo, "conecta_unsa.composicion") and ruta.as_posix() not in ENTRADAS_COMPOSICION:
                infracciones.append(f"{ruta}:{linea} usa composición desde una entrada interna")
            partes = modulo.split(".")
            if len(partes) < 2 or partes[0] != "apps" or partes[1] == consumidor:
                continue
            proveedor = partes[1]
            if any(es_entrada(modulo, entrada) for entrada in PRESENTACION.get(ruta.as_posix(), ())):
                continue
            grafo[consumidor].add(proveedor)
            if proveedor not in DEPENDENCIAS[consumidor] or not contrato(modulo, proveedor):
                infracciones.append(f"{ruta}:{linea} importa {modulo} fuera del contrato permitido")

    try:
        tuple(TopologicalSorter(grafo).static_order())
    except CycleError as error:
        infracciones.append("Ciclo entre contextos: " + " → ".join(error.args[1]))
    assert not infracciones, "\n" + "\n".join(infracciones)


def test_composicion_web_usa_fronteras_publicas():
    infracciones = []
    for archivo in archivos_python(RAIZ / "conecta_unsa" / "composicion"):
        ruta = archivo.relative_to(RAIZ)
        if ruta.as_posix() in SEMILLAS_COMPUESTAS:
            continue
        for modulo, linea in imports(archivo):
            if not modulo.startswith("apps."):
                continue
            if not contrato(modulo, modulo.split(".")[1]) and modulo not in ADAPTADORES_COMPOSICION:
                infracciones.append(f"{ruta}:{linea} usa {modulo} fuera de la entrada pública")
    assert not infracciones, "\n" + "\n".join(infracciones)


def test_modelos_no_navegan_relaciones_de_negocio_ajenas():
    infracciones = []
    for modelo in django_apps.get_models(include_auto_created=True):
        contexto = modelo._meta.app_label
        if contexto not in DEPENDENCIAS:
            continue
        for campo in (*modelo._meta.fields, *modelo._meta.many_to_many):
            destino = campo.related_model
            if destino and destino._meta.app_label in DEPENDENCIAS and destino._meta.app_label != contexto:
                infracciones.append(f"{modelo._meta.label}.{campo.name} → {destino._meta.label}")
    assert not infracciones, "\n" + "\n".join(infracciones)
