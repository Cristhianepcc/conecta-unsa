"""Valida la trazabilidad de Gherkin a las solicitudes Newman."""

import json
import re
from pathlib import Path

from gherkin.parser import Parser

DOCS = Path(__file__).resolve().parents[1] / "docs"
WHEN = re.compile(r"se envía (\w+) (\S+)(?: con el siguiente JSON)?")
THEN = re.compile(r"la respuesta tiene estado HTTP (\d{3})")


def exigir(condicion, detalle):
    if not condicion:
        raise ValueError(detalle)


def escenarios_gherkin():
    inventario = {}
    archivos = sorted((DOCS / "bdd").rglob("*.feature"))
    for archivo in archivos:
        feature = Parser().parse(archivo.read_text(encoding="utf-8"))["feature"]
        for nodo in feature["children"]:
            escenario = nodo["scenario"]
            clave = (archivo.parent.name, feature["name"], escenario["name"])
            exigir(clave not in inventario, f"Gherkin duplica {clave}")
            pasos = escenario["steps"]
            tipos = [paso["keyword"].strip() for paso in pasos]
            exigir(tipos[:3] == ["Given", "When", "Then"] and set(tipos[3:]) == {"And"},
                   f"Pasos BDD incompletos en {clave}")
            when = WHEN.fullmatch(pasos[1]["text"])
            then = THEN.fullmatch(pasos[2]["text"])
            exigir(when and then, f"Falta método, ruta o estado HTTP en {clave}")
            inventario[clave] = (*when.groups(), int(then[1]))
    return archivos, inventario


def main():
    features, escenarios = escenarios_gherkin()
    postman = DOCS / "postman"
    colecciones = sorted(postman.glob("*.postman_collection.json"))
    rutas_vistas = set()
    for archivo in colecciones:
        modulo = archivo.name.split(".")[0]
        coleccion = json.loads(archivo.read_text(encoding="utf-8"))
        for carpeta in coleccion["item"]:
            for item in carpeta["item"]:
                clave = (modulo, carpeta["name"], item["name"])
                exigir(clave in escenarios and clave not in rutas_vistas, f"Solicitud sin escenario único: {clave}")
                metodo, ruta, estado = escenarios[clave]
                solicitud = item["request"]
                exigir(solicitud["method"] == metodo and solicitud["url"]["raw"] == "{{base_url}}" + ruta,
                       f"El método o la ruta difiere en {clave}")
                scripts = {evento["listen"]: "\n".join(evento["script"]["exec"]) for evento in item["event"]}
                exigir(scripts.get("prerequest") and f"pm.expect(pm.response.code).to.equal({estado})" in scripts["test"],
                       f"Falta la precondición o la aserción HTTP en {clave}")
                rutas_vistas.add(clave)
    exigir(rutas_vistas == escenarios.keys(), f"Escenarios sin solicitud: {escenarios.keys() - rutas_vistas}")
    print(f"{len(features)} features, {len(colecciones)} colecciones, {len(rutas_vistas)} escenarios concordantes.")


if __name__ == "__main__":
    main()
