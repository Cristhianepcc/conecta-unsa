"""Comprueba el Context Map en los imports y el esquema ORM actual."""

import ast
from graphlib import CycleError, TopologicalSorter
from importlib.util import resolve_name
from pathlib import Path
from sys import stdlib_module_names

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

# Operaciones y proyecciones que pueden cruzar una frontera.
# Una función interna en un módulo público mantiene su visibilidad local.
CONTRATOS_PUBLICOS = {
    "apps.core.aplicacion.configuracion": {
        "admin_autorizado", "estados_habilitados", "estados_habilitados_por_tipo",
        "parametros_convocatoria", "pesos_transparencia", "tipos_habilitados",
    },
    "apps.core.aplicacion.demo": {"correo_admin_demo"},
    "apps.taxonomia.aplicacion.catalogo": {
        "carrera_activa_por_nombre", "carreras_activas", "carreras_catalogadas",
        "carreras_por_ids", "catalogo", "expandir",
    },
    "apps.usuarios.aplicacion.contratos": {
        "Actor", "Destinatario", "actor_autenticado", "asignar_rol_reclutador", "bloquear_registro_cuenta", "contar_talentos",
        "destinatario_con_talento", "destinatarios_con_talento", "perfil_matching",
        "registrar_cuenta_reclutador", "talentos_por_carrera_y_estado",
    },
    "apps.empresas.aplicacion.contratos": {
        "EmpresaFicha", "buscar_empresa_ids", "empresa_de_reclutador", "empresa_para_publicacion",
        "fichas_empresa", "opciones_empresa", "reclutador_de_empresa",
    },
    "apps.convocatorias.aplicacion.consultas": {
        "FichaConvocatoria", "NoEncontrada", "alternar_guardado", "candidata_por_id",
        "candidatas_vigentes", "carreras_de_ficha", "datos_panel_empresa", "datos_portada", "detalle",
        "guardadas", "historial", "ids_guardados", "medio_postulacion", "registrar_vista",
    },
    "apps.convocatorias.aplicacion.editor": {"contexto_editor", "corregir_y_reenviar", "enviar"},
    "apps.convocatorias.aplicacion.moderacion": {
        "TransicionInvalida", "aprobar_lote", "bandeja", "decidir_revision", "revision",
    },
    "apps.matching.aplicacion.recomendaciones": {"alcance", "alcances", "evaluar", "evaluar_varias", "feed"},
    "apps.notificaciones.aplicacion.avisos": {"buzon", "crear_aviso_observacion", "marcar_leidas"},
    "apps.integraciones.padron": {"ResultadoPadron", "consultar_dni", "dni_valido"},
}

# Los adaptadores de Django quedan fuera del grafo de dependencias de negocio.
PRESENTACION = {
    "apps/core/views.py": {
        "apps.convocatorias.aplicacion.consultas", "apps.convocatorias.aplicacion.moderacion",
        "apps.usuarios.aplicacion.contratos", "apps.usuarios.decorators",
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
ADAPTADORES_DJANGO = {
    "apps.convocatorias.presentacion.editor": {"campos_limpios", "formulario_editor"},
    "apps.usuarios.decorators": {"admin_required", "egresado_required", "empresa_required"},
    "apps.usuarios.presentacion.panel": {"perfil_panel"},
}


def es_entrada(modulo, entrada):
    return modulo == entrada or modulo.startswith(f"{entrada}.")


def contrato(modulo, nombres, modulos=CONTRATOS_PUBLICOS):
    if modulo == "apps.core.constants":
        return True
    return bool(nombres) and set(nombres).issubset(modulos.get(modulo, ()))


def imports(archivo):
    archivo_relativo = archivo.relative_to(RAIZ)
    paquete = ".".join(archivo_relativo.parts[:-1])
    for nodo in ast.walk(ast.parse(archivo.read_text(encoding="utf-8"))):
        if isinstance(nodo, ast.Import):
            yield from ((nombre.name, (), nodo.lineno) for nombre in nodo.names)
        elif isinstance(nodo, ast.ImportFrom):
            modulo = nodo.module or ""
            if nodo.level:
                modulo = resolve_name("." * nodo.level + modulo, paquete)
            if modulo == "apps" or modulo.count(".") == 1 and modulo.startswith("apps."):
                yield from ((f"{modulo}.{nombre.name}", (), nodo.lineno) for nombre in nodo.names)
            else:
                yield modulo, tuple(nombre.name for nombre in nodo.names), nodo.lineno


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
        for modulo, nombres, linea in imports(archivo):
            if es_entrada(modulo, "conecta_unsa.composicion") and ruta.as_posix() not in ENTRADAS_COMPOSICION:
                infracciones.append(f"{ruta}:{linea} usa composición desde una entrada interna")
            partes = modulo.split(".")
            if len(partes) < 2 or partes[0] != "apps" or partes[1] == consumidor:
                continue
            proveedor = partes[1]
            if modulo in PRESENTACION.get(ruta.as_posix(), ()):
                if contrato(modulo, nombres) or contrato(modulo, nombres, ADAPTADORES_DJANGO):
                    continue
                infracciones.append(f"{ruta}:{linea} usa operaciones internas de {modulo}: {nombres}")
                continue
            grafo[consumidor].add(proveedor)
            if proveedor not in DEPENDENCIAS[consumidor] or not contrato(modulo, nombres):
                infracciones.append(f"{ruta}:{linea} importa {modulo} {nombres} fuera del contrato permitido")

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
        for modulo, nombres, linea in imports(archivo):
            if not modulo.startswith("apps."):
                continue
            if not contrato(modulo, nombres) and not contrato(modulo, nombres, ADAPTADORES_DJANGO):
                infracciones.append(f"{ruta}:{linea} usa {modulo} {nombres} fuera de la entrada pública")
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

def test_dominio_independiente_de_django_y_de_otras_capas():
    infracciones = []
    for archivo in archivos_python(RAIZ / "apps"):
        ruta = archivo.relative_to(RAIZ)
        if ruta.parts[2:3] != ("dominio",):
            continue
        propio = f"apps.{ruta.parts[1]}.dominio"
        for modulo, _, linea in imports(archivo):
            if (
                modulo.split(".")[0] in stdlib_module_names
                or modulo == "apps.core.constants"
                or es_entrada(modulo, propio)
            ):
                continue
            infracciones.append(f"{ruta}:{linea} depende de {modulo}")
    assert not infracciones, "\n" + "\n".join(infracciones)


def test_entradas_publicas_excluyen_helpers_y_modulos_internos():
    assert contrato("apps.convocatorias.aplicacion.consultas", ("candidatas_vigentes",))
    assert not contrato("apps.convocatorias.aplicacion.consultas", ("proyectar",))
    assert not contrato("apps.convocatorias.aplicacion.consultas", ("*",))
    assert not contrato("apps.usuarios.aplicacion.preferencias", ("guardar_preferencias",))

def test_api_usa_contratos_y_adaptadores_de_entrada():
    adaptadores_explicitos = {
        "apps.empresas.presentacion",
        "apps.usuarios.infraestructura.jwt",
        "apps.usuarios.infraestructura.sesion_institucional",
    }
    infracciones = []
    for archivo in archivos_python(RAIZ / "conecta_unsa" / "api"):
        for modulo, _, linea in imports(archivo):
            if not modulo.startswith("apps."):
                continue
            if (
                len(modulo.split(".")) >= 3 and modulo.split(".")[2] == "aplicacion"
                or modulo in adaptadores_explicitos
                or modulo in {"apps.core.constants", "apps.integraciones.padron"}
            ):
                continue
            infracciones.append(f"{archivo.name}:{linea} importa {modulo}")
    assert not infracciones, "\n" + "\n".join(infracciones)
