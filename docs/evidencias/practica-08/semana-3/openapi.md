# OpenAPI 3.0 y Swagger

El archivo [docs/openapi.yaml](../../../openapi.yaml) se genera con drf-spectacular sobre los adaptadores vigentes. Define las 33 operaciones, los esquemas reutilizables, los códigos de error, el Bearer JWT y el canje institucional mediante sesión y CSRF. EMP-01 y EMP-03 documentan JSON y multipart. Las respuestas 204 carecen de contenido.

~~~bash
python manage.py spectacular --file docs/openapi.yaml --validate --fail-on-warn
python -m pytest conecta_unsa/api/test_esquema.py
~~~

La prueba compara el esquema generado con el YAML versionado, las rutas y métodos reales de Django, el contrato REST y las colecciones Postman. Swagger UI se sirve en /api/v1/swagger/ y usa recursos del sidecar local. La especificación HTTP está en /api/v1/openapi/.
