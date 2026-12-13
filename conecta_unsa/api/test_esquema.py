import json
import re

import yaml
from django.conf import settings
from django.test import SimpleTestCase
from django.urls import get_resolver, reverse
from drf_spectacular.generators import SchemaGenerator
from drf_spectacular.validation import validate_schema

from conecta_unsa.api.esquema import multipart


class OpenAPITests(SimpleTestCase):
    def test_campos_multipart_no_comparten_el_esquema_mutable(self):
        esquema = multipart(("empresa", "reclutador"))
        esquema["properties"]["empresa"]["format"] = "binary"
        self.assertNotIn("format", esquema["properties"]["reclutador"])

    def test_ruta_api_inexistente_responde_404_para_metodos_soportados(self):
        for metodo in ("get", "head", "options", "post", "put", "patch", "delete"):
            with self.subTest(metodo=metodo):
                respuesta = getattr(self.client, metodo)("/api/v1/no-existe/")
                self.assertEqual(respuesta.status_code, 404)

    def test_esquema_cubre_las_vistas_contratos_y_solicitudes_postman(self):
        esquema = SchemaGenerator().get_schema(request=None, public=True)
        validar = yaml.safe_load((settings.BASE_DIR / "docs" / "openapi.yaml").read_text(encoding="utf-8"))
        self.assertEqual(esquema, validar)
        validate_schema(esquema)
        self.assertEqual(esquema["openapi"], "3.0.3")
        rutas = {
            (metodo.upper(), ruta): datos["operationId"]
            for ruta, metodos in esquema["paths"].items() for metodo, datos in metodos.items()
        }
        contratos = (settings.BASE_DIR / "docs" / "api" / "contratos-v1.md").read_text(encoding="utf-8")
        esperadas = {
            (metodo, ruta): identificador
            for identificador, metodo, ruta in re.findall(
                r"\| ([A-Z]+-\d+) · \`(GET|POST|PUT|PATCH|DELETE) (/api/v1/[^\x60]+)\`", contratos,
            )
        }
        self.assertEqual(len(rutas), 36)
        self.assertEqual(rutas, esperadas)

        adaptadores = set()
        resolver = get_resolver()
        api = next(p for p in resolver.url_patterns if getattr(p, "namespace", "") == "api_v1")
        for patron in api.url_patterns:
            if not getattr(patron, "name", None) or patron.name in {"openapi", "swagger"}:
                continue
            ruta = "/api/v1/" + re.sub(r"<\w+:(\w+)>", r"{\1}", str(patron.pattern))
            clase = patron.callback.cls
            adaptadores.update(
                (metodo.upper(), ruta) for metodo in clase.http_method_names
                if metodo not in {"options", "head", "trace"} and hasattr(clase, metodo)
            )
        self.assertEqual(adaptadores, set(rutas))

        patrones = {par: "^" + re.sub(r"\{\w+\}", "[^/]+", par[1]) + "$" for par in rutas}
        verificados = set()
        for p in (settings.BASE_DIR / "docs" / "postman").glob("*.postman_collection.json"):
            coleccion = json.loads(p.read_text(encoding="utf-8"))
            for grupo in coleccion["item"]:
                for escenario in grupo["item"]:
                    solicitud = escenario["request"]
                    url = solicitud["url"]["raw"].split("?", 1)[0].removeprefix("{{base_url}}")
                    encontrados = [
                        par for par, patron in patrones.items()
                        if solicitud["method"] == par[0] and re.fullmatch(patron, url)
                    ]
                    exactos = [par for par in encontrados if par[1] == url]
                    self.assertEqual(len(exactos or encontrados), 1, escenario["name"])
                    verificados.add((exactos or encontrados)[0])
        self.assertEqual(verificados, set(rutas))

    def test_swagger_y_esquema_publicos(self):
        swagger = self.client.get(reverse("api_v1:swagger"))
        self.assertEqual(swagger.status_code, 200)
        self.assertContains(swagger, "swagger-ui")
        respuesta = self.client.get(reverse("api_v1:openapi"))
        self.assertEqual(respuesta.status_code, 200)
