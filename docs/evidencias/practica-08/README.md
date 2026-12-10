# Práctica 08 · Evidencias

La [semana 3](semana-3/informe-final.md) contiene el cierre técnico, OpenAPI, las 33 operaciones REST, los 70 escenarios y las pruebas del frontend.

## Semana 2

CONECTA UNSA tiene un único despliegue Django con siete contextos de negocio y un adaptador de padrón. Las puertas HTML y la API existente de DNI se verificaron en PostgreSQL 16. La semana 2 dejó el diseño de las 33 operaciones REST v1, JWT y el contrato inicial para la implementación.

| Evidencia | Contenido |
| --- | --- |
| [Auditoría](auditoria.md) | Comparación de arquitectura, C01–C16, propiedad de datos y cuatro decisiones pendientes de ratificación. |
| [Resultados y trazabilidad](validacion-y-trazabilidad.md) | Pruebas, cobertura, migraciones, PR, responsables y cumplimiento. |
| [Jenkins, SonarQube y capturas](validacion-ci.md) | Bloqueos constatados, requisitos reproducibles de la instancia del equipo y pantallas pendientes. |
| [Guion de presentación](guion-presentacion.md) | Secuencia de exposición, ejemplos de commits y contribuciones del equipo. |
| [Demostración](demo-reproducible.md) | Preparación de datos sintéticos, rutas y resultados que puede mostrar el jurado. |
| [Newman](newman-resumen.json) | Cinco respuestas íntegramente comprobadas con diez aserciones. El resumen guarda nombres de caso y códigos HTTP. |

## Diagramas

| Vista | Fuente Mermaid | SVG |
| --- | --- | --- |
| Fronteras anteriores | [Mermaid](diagramas/dependencias-antes.mmd) | [SVG](diagramas/dependencias-antes.svg) |
| Context Map actual | [Mermaid](diagramas/context-map.mmd) | [SVG](diagramas/context-map.svg) |
| Capas y datos | [Mermaid](diagramas/capas-y-datos.mmd) | [SVG](diagramas/capas-y-datos.svg) |

Los SVG se exportaron con [Mermaid CLI](https://github.com/mermaid-js/mermaid-cli). El gráfico anterior muestra las dependencias representativas del diagnóstico. El Context Map muestra las relaciones permitidas y ubica la composición fuera del grafo de negocio.

## Entrega BDD

El equipo informó la entrega al docente. La auditoría cotejó el ZIP de 25 archivos con las especificaciones, las colecciones, su entorno y los contratos conservados en el repositorio. El ZIP contiene los artefactos de texto. Para adjuntar las dos capturas requeridas, consulta el [procedimiento de Postman](../../postman/README.md#capturas-para-la-entrega).

- [Especificaciones Gherkin](../../bdd/)
- [Colecciones y entorno Postman](../../postman/)
- [Inventario funcional](../../api/inventario.md) y [contratos REST v1](../../api/contratos-v1.md)

## Aplicación en ejecución

- [Portada](capturas/portada-demo.png). Métricas calculadas sobre datos sintéticos de PostgreSQL.
- [Bandeja de moderación](capturas/moderacion-demo.png). Revisión realizada con el perfil de demo local.

Las dos imágenes se capturaron en la aplicación Django mediante Selenium.
