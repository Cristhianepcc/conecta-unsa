# Implementación modular · Práctica 08

El [Context Map](context-map.md) define las fronteras de negocio. Los bloques 3 a 5 aplican los contratos dentro de las apps Django existentes. Los [contratos REST v1](../api/contratos-v1.md) siguen siendo el diseño de la futura interfaz.

| Bloque | Cambio físico | Contratos y trazabilidad |
| --- | --- | --- |
| 3 | Configuración operativa en aplicación de Core. Catálogo y borrado protegido de Taxonomía. Identidad, talento y padrón con referencias académicas por ID. | C01–C04, C05–C07 y C16. PR #39 y #40. |
| 4 | Convocatorias posee publicación, moderación, transparencia e interacciones. Su persistencia conserva los IDs de empresa y carreras. Matching puntúa proyecciones por lote y el detalle se arma en composición. | Adelantos C08 y C15 en PR #41 y #42. C09–C13 en PR #43. C14 en PR #44. |
| 5 | Composición del editor y dashboard de Empresas. Buzón, resumen y entrega de correo en Notificaciones. Portada y semilla coordinada fuera de la configuración de Core. | C08 y C15 completos en PR #45 y #46. Cierre de Core en la rama `refactor/ddd-core-cierre`. |

## Dependencias verificadas

- Matching consulta C09, C01 y C06. El detalle combina C11 y C14 en composición. La observación combina C13, C08 y C15 en una transacción cuando hay destinatario.
- Empresas aprovisiona cuentas mediante C05. El panel y editor usan las entradas de Convocatorias y Matching desde composición. Notificaciones usa C07 y C14 y conserva la propiedad del historial.
- Configuración operativa consulta sus propias tablas. Core mantiene la entrada administrativa sobre C05 y C13. La portada combina C04 y C12. Los comandos de demostración que crean o consultan datos de varias apps pasan por composición.
- Las excepciones de presentación son los adaptadores Django de roles, editor, panel de talento y validación de IDs en el admin del historial. Las FK a cuentas Django, las restricciones de las tablas históricas y la protección de borrado de carreras conservan la integridad con los IDs escalares.
- `conecta_unsa/test_arquitectura.py` examina imports, ciclos y relaciones ORM entre apps de negocio. Las migraciones históricas y las semillas explícitamente compuestas conservan sus dependencias de infraestructura.

## Migraciones de PostgreSQL

| Migración | Conservación verificada |
| --- | --- |
| `usuarios.0006_referencias_taxonomia_por_id` | Carrera principal, incluidos nulos, y pares de carreras adicionales con IDs persistidos. Se reutilizan columna, tabla de vínculos y restricciones. |
| `convocatorias.0004_referencias_empresa_y_carreras` | Referencia de empresa y pares de carreras objetivo con sus IDs. Se conservan las restricciones físicas preexistentes. |
| `notificaciones.0002_historial_por_id` | IDs y pares del historial, índices y unicidad. La FK de convocatoria conserva la eliminación de vínculos mediante cascada de PostgreSQL. La reversión restaura la política original de la FK. |

Se comprobó el avance, la reversión y la reaplicación de cada migración con datos históricos representativos. Las pruebas de Django también preparan una base PostgreSQL nueva y verifican los flujos de aplicación.

## Verificación local

- La línea base de la revisión anterior al Bloque 3 aprobó 172 pruebas de aplicaciones y cinco funcionales. La cobertura de aplicaciones fue del 80 %.
- El cierre aprobó 191 pruebas en PostgreSQL 16, incluidas cinco Selenium y tres comprobaciones de arquitectura. La cobertura de ramas y líneas fue del 81 % en aplicaciones y proyecto, y del 84 % para las aplicaciones.
- Pasaron `manage.py check`, `makemigrations --check --dry-run`, `migrate --check` y `git diff --check`. Se probaron dos ejecuciones de `seed_demo` con descarga de imágenes simulada e IDs estables.
- El alcance de las convocatorias del panel usa dos consultas para el lote. El desglose de transparencia comparte una lectura de pesos. Se ensayó el envío con backend de correo en memoria.

## Validaciones pendientes del equipo

El issue #33 conserva las cuatro decisiones provisionales para ratificación. Los issues #25–#32 permanecen abiertos para las validaciones exigidas en Jenkins. El [registro del Bloque 6](../evidencias/practica-08/validacion-y-trazabilidad.md) consolida la verificación integral local. El Quality Gate de SonarQube queda pendiente de ejecución en la instancia del equipo.
