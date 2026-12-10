# Resultados y trazabilidad

La revisión inicial fue `c6a17aaab1ef774d2969c2d90608f6df275ff906`. El [PR #48](https://github.com/Cristhianepcc/conecta-unsa/pull/48) integró la corrección de Convocatorias y su regresión. La rama `chore/pr8-validacion-integral` reúne la auditoría, sus controles y esta evidencia. El merge y la revisión definitiva se consultan en el historial de `development`.

## Validación reproducida

| Evidencia | Bloques 3–5 | Bloque 6 |
| --- | --- | --- |
| Suite PostgreSQL 16 | 191 aprobadas | **195 aprobadas, 0 fallidas** |
| Selenium | 5 | 5 |
| Arquitectura | 3 | 5 |
| Cobertura combinada de líneas y ramas en `apps` | 84 % | 84 % |
| Cobertura combinada en `apps` y `conecta_unsa` | 81 % | 81 % |
| Escenarios de DNI ejecutados con Newman | 5 en la validación de Bloque 1 sobre SQLite | 5 y 10 aserciones en PostgreSQL 16.16 |
| REST v1 | 65 escenarios pendientes | 65 escenarios pendientes |

`manage.py check`, `makemigrations --check --dry-run`, `migrate --check` y `git diff --check` pasaron. La base histórica y la de DNI fueron distintas de la usada por pytest. La aplicación ejecutó las pruebas con correo en memoria y una instancia PostgreSQL accesible solo en loopback. Se generaron JUnit y XML de cobertura fuera del repositorio. WhiteNoise y Selenium emitieron avisos sobre el directorio de estáticos compilados y una API obsoleta del driver. Las cinco pruebas de navegador terminaron satisfactoriamente.

| Migración | Avance, reversión y reaplicación |
| --- | --- |
| `usuarios.0006_referencias_taxonomia_por_id` | Conservó IDs, nulos, pares de carreras, incluidas inactivas, y restricciones. |
| `convocatorias.0004_referencias_empresa_y_carreras` | Conservó IDs de empresa, convocatorias y pares de carreras objetivo. Coincidieron las restricciones antes y después. |
| `notificaciones.0002_historial_por_id` | Conservó IDs, pares de historial, unicidad e índices. La reversión restableció la acción original de la FK. La reaplicación restauró la cascada sobre vínculos y conservó las filas padre del historial. |

## Estado por issue

| Issue | Responsable | Criterio y evidencia disponible | Estado |
| --- | --- | --- | --- |
| [#25](https://github.com/Cristhianepcc/conecta-unsa/issues/25) | rcenaov | C08/C10/C12/C14 documentados. Edición, publicación, propiedad, conteos y alta atómica comprobados. PR #41, #45 y #48. | Abierto · Jenkins |
| [#26](https://github.com/Cristhianepcc/conecta-unsa/issues/26) | chriistmas | Límite de Core, portada separada y administración por contratos. Se comprobaron métricas, permisos y moderación. PR #39 y #47. | Abierto · Jenkins |
| [#27](https://github.com/Cristhianepcc/conecta-unsa/issues/27) | chriistmas | C01–C03 y consumidores directos migrados. Pruebas de configuración sembrada, valores faltantes y pesos de respaldo. PR #39, #43, #44 y #47. | Abierto · Jenkins |
| [#28](https://github.com/Cristhianepcc/conecta-unsa/issues/28) | luissfernando | Ownership de Empresa, Carrera y Convocatoria registrado. Migración incremental validada con filas históricas y PostgreSQL nuevo. PR #43 y #48. | Abierto · Jenkins y ratificación del mapa |
| [#29](https://github.com/Cristhianepcc/conecta-unsa/issues/29) | luissfernando | C09/C11/C14 documentados. Ciclo eliminado y flujos de detalle, guardado, recomendación y postulación cubiertos. PR #43, #44 y #48. | Abierto · Jenkins |
| [#30](https://github.com/Cristhianepcc/conecta-unsa/issues/30) | Fllosam | C04/C06, propiedad de los perfiles y migración de carreras preservados. Pasaron alta, preferencias y ensayos con nulos e inactivos. PR #40. | Abierto · Jenkins y ratificación del mapa |
| [#31](https://github.com/Cristhianepcc/conecta-unsa/issues/31) | JPostigo48 | C07/C14/C15 separan consultas, historial y avisos. Se comprobaron destinatarios, contenido, deduplicación y rollback del aviso. PR #42, #43 y #46. | Abierto · Jenkins y ratificación del mapa |
| [#32](https://github.com/Cristhianepcc/conecta-unsa/issues/32) | Cristhianepcc | C01/C06/C09 sustituyen las lecturas directas. Pasaron elegibilidad, orden, compatibilidad y pruebas de cantidad de consultas. PR #44 y #47. | Abierto · Jenkins |
| [#33](https://github.com/Cristhianepcc/conecta-unsa/issues/33) | Cristhianepcc | Context Map, ownership, dependencias y trazabilidad DDD-01 a DDD-08 consolidados. PR #38 y auditoría del Bloque 6. | Abierto · ratificación del equipo |
| [#34](https://github.com/Cristhianepcc/conecta-unsa/issues/34) | JPostigo48 | El diseño del PR #37 inventaría 33 operaciones y la futura autenticación. | Abierto · REST v1 y JWT |
| [#35](https://github.com/Cristhianepcc/conecta-unsa/issues/35) | JPostigo48 y Cristhianepcc | El ZIP de 25 archivos coincide con Git. Se verificaron 13 features, 70 escenarios, ocho colecciones, 13 carpetas, 70 requests, 140 scripts y un entorno con variables sensibles vacías. Newman verificó los cinco requests existentes. | Abierto · falta cotejar las dos capturas entregadas |
| [#36](https://github.com/Cristhianepcc/conecta-unsa/issues/36) | JPostigo48 y Fllosam | El contrato definitivo depende de los endpoints v1. | Abierto · OpenAPI, Swagger Editor y captura |

La entrega al docente fue reportada por el equipo. Las capturas de Postman quedan pendientes de comprobación en esta auditoría. GitHub Projects devolvió `INSUFFICIENT_SCOPES` y el repositorio carece de workflows de Actions.

## Historial integrado

| Rama | Commits de trabajo | Pull Request |
| --- | --- | --- |
| `feature/bdd-postman` | `cd75a72` · `980b3a9` · `057362b` · `d9f1915` | [#37](https://github.com/Cristhianepcc/conecta-unsa/pull/37) |
| `docs/context-map` | `e481eb2` · `70375c6` · `9eff8db` · `d83e48f` | [#38](https://github.com/Cristhianepcc/conecta-unsa/pull/38) |
| `refactor/ddd-core` | `a34b99f` | [#39](https://github.com/Cristhianepcc/conecta-unsa/pull/39) |
| `refactor/ddd-usuarios` | `ab5cc72` | [#40](https://github.com/Cristhianepcc/conecta-unsa/pull/40) |
| `refactor/ddd-empresas-contrato` | `7bae37d` | [#41](https://github.com/Cristhianepcc/conecta-unsa/pull/41) |
| `refactor/ddd-notificaciones-contrato` | `2815745` | [#42](https://github.com/Cristhianepcc/conecta-unsa/pull/42) |
| `refactor/ddd-convocatorias` | `47a248d` | [#43](https://github.com/Cristhianepcc/conecta-unsa/pull/43) |
| `refactor/ddd-matching` | `0d0b4d6` | [#44](https://github.com/Cristhianepcc/conecta-unsa/pull/44) |
| `refactor/ddd-empresas` | `ce4dab1` | [#45](https://github.com/Cristhianepcc/conecta-unsa/pull/45) |
| `refactor/ddd-notificaciones` | `d60f87d` | [#46](https://github.com/Cristhianepcc/conecta-unsa/pull/46) |
| `refactor/ddd-core-cierre` | `e235c48` · `10ce1e6` · `c79cf0c` | [#47](https://github.com/Cristhianepcc/conecta-unsa/pull/47) |
| `fix/pr8-convocatorias-validacion` | `97c4e75` · `90a495a` | [#48](https://github.com/Cristhianepcc/conecta-unsa/pull/48) |

## Cumplimiento de semana 2

| Requisito | Estado |
| --- | --- |
| Repositorio sincronizado y ramas trazables | Verificado mediante merge commits que preservan los commits de trabajo. |
| Auditoría DDD, contratos y capas | Verificada. C12 completado, retorno HTML protegido y fronteras automatizadas por módulo y símbolo. |
| Pruebas y migraciones | Verificadas en PostgreSQL 16.16, incluido Selenium y los tres ensayos históricos. |
| Gherkin, Postman y API existente | Verificados estáticamente y con Newman para la ruta DNI existente. |
| Jenkins y SonarQube | Pendientes en la instancia del equipo. [Procedimiento](validacion-ci.md) |
| Ratificación DDD y cierre de issues | Pendientes en GitHub por los criterios indicados arriba. |
| Evidencia y guion | [Disponibles](README.md) para la exposición. |
| Semana 3 | REST v1, JWT, OpenAPI y separación del frontend se mantienen en el alcance posterior. |

El proyecto está preparado para mostrar la arquitectura, la aplicación local y las pruebas al docente. El cierre formal permanece sujeto a Jenkins, Quality Gate, ratificación del Context Map y comprobación de las capturas de Postman.
