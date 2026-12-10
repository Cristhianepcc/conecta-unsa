# Auditoría arquitectónica de la semana 2

El [diagnóstico del Bloque 2](../../architecture/diagnostico.md) identificó 22 dependencias relevantes. En la implementación, las dependencias admitidas entre los siete contextos de negocio y el padrón se comprueban por dirección y por nombre de operación. El [Context Map](../../architecture/context-map.md), la [arquitectura objetivo](../../architecture/arquitectura-objetivo.md) y el [plan de migración](../../architecture/plan-migracion.md) explican el diseño de referencia.

| Antes | Revisión integrada |
| --- | --- |
| Convocatorias importaba Matching para su detalle y Matching consultaba el ORM de Convocatorias. | Matching lee C09. La composición del detalle combina C11 con C14. |
| Empresas importaba formularios, flujo y modelos internos de Convocatorias. | El editor de composición usa C08 y C10, y el panel agrega resultados de C12 y C14. |
| Matching y Convocatorias leían tablas de configuración. Core reunía lógica de datos y pantallas. | C01–C03 publican consultas de configuración. Portada y semillas coordinadas están en composición. Core conserva la entrada administrativa de C13. |
| Perfiles, convocatorias y resúmenes navegaban relaciones ORM de otros contextos. | Los propietarios usan IDs y tablas de vínculos propias. PostgreSQL conserva la integridad de las referencias. |
| Notificaciones obtenía destinatarios y recomendaciones mediante internals. | C07 aporta destinatarios, C14 recomendaciones y C15 buzón, lectura y avisos. |

## Contratos confirmados

| Contrato | Entrada o consumidor verificado |
| --- | --- |
| C01 | `apps/core/aplicacion/configuracion.py`. Elegibilidad de Matching por tipo y estado. |
| C02 | Configuración publica parámetros y pesos. Convocatorias aplica límites, fallbacks y transparencia. |
| C03 | Configuración consulta la allowlist. Usuarios resuelve el rol de la sesión. |
| C04 | `apps/taxonomia/aplicacion/catalogo.py`. Catálogo activo, lecturas históricas por ID, expansión y búsqueda para el padrón. |
| C05 | `apps/usuarios/aplicacion/contratos.py`. Actor autenticado y alta de cuenta de reclutador dentro de la transacción de Empresas. |
| C06 | Usuarios aporta proyecciones de perfiles y conteos agrupados. Matching conserva alcance y ranking. |
| C07 | Usuarios proyecta destinatarios de resumen o comunicado. Notificaciones conserva el saludo y el filtro de frecuencia. |
| C08 | `apps/empresas/aplicacion/contratos.py`. Identidad, vínculo, activación y ficha para publicar y editar. |
| C09 | `apps/convocatorias/aplicacion/consultas.py`. Candidatas vigentes por tipo y carrera. |
| C10 | `apps/convocatorias/aplicacion/editor.py`. Propiedad del recurso, publicación y reenvío con el flujo de borrador HTML. |
| C11 | Consultas de detalle, historial y guardadas. El retorno del formulario admite destinos del sitio. |
| C12 | Agregados de portada y conteos por estado de la empresa. El panel consume los conteos del contrato. |
| C13 | `apps/convocatorias/aplicacion/moderacion.py`. Bandeja, revisión, aprobación y observación. |
| C14 | `apps/matching/aplicacion/recomendaciones.py`. Gate 1 y Gate 2, ranking, compatibilidad y alcance por lote. |
| C15 | `apps/notificaciones/aplicacion/avisos.py`. Bandeja del destinatario, marcado de lectura y aviso de observación. |
| C16 | `apps/integraciones/padron.py`. Validación de formato y consulta de carrera activa. La ruta Django conserva sesión, JSON y estados. |

## Controles de frontera

- La prueba de arquitectura comprueba imports absolutos y relativos, relaciones ORM de negocio y orden topológico de las dependencias. Cada consumidor debe importar operaciones y DTOs concretos. Un símbolo auxiliar dentro de un módulo de aplicación queda reservado a su contexto.
- Las políticas de dominio usan la biblioteca estándar, las políticas del contexto y el vocabulario puro de configuración. La prueba rechaza imports de Django, persistencia, aplicación, presentación y composición desde los módulos de dominio.
- Django conserva los adaptadores de roles y formularios, el montaje de URLs, la comprobación de IDs en el Admin del historial y la coordinación de semillas. Los permisos HTML y las referencias a cuentas Django forman parte de la integración con el framework.
- El Admin, los formularios, los comandos, la autenticación y la persistencia se revisaron junto a las suites del proyecto. La auditoría automatizada cubre referencias estáticas en Python y el esquema registrado en Django.

La separación física sigue las convenciones de Django. Los modelos se registran desde `models.py` y los casos de uso de aplicación usan el ORM de su propio contexto cuando corresponde. La modularización concentra el aislamiento de políticas en `dominio/` y la composición transversal en `conecta_unsa/composicion/`.

## Decisiones técnicas provisionales

| Decisión | Implementación revisada |
| --- | --- |
| La moderación pertenece a Convocatorias. Core conserva su orquestación administrativa. | C13 decide el estado y composición encadena los efectos. |
| Taxonomía restringe el borrado de carreras con referencias. | Se conserva la protección de la aplicación y las FK vigentes. |
| La observación y su aviso se confirman juntas cuando existe un reclutador. | Una transacción revierte comentario y estado si falla la escritura del aviso. La observación sin destinatario también está probada. |
| Se mantienen las referencias a cuentas Django necesarias para autenticar. | Los modelos de negocio conservan los vínculos autorizados al usuario del framework. |

El mapa técnico está consolidado en los [diagramas de esta evidencia](README.md#diagramas). La confirmación de las cuatro decisiones pertenece al equipo. [Issue #33](https://github.com/Cristhianepcc/conecta-unsa/issues/33)
