# Plan de migración incremental

Práctica 08 · Bloque 2 · #33 · Responsable asignado: Cristhianepcc.

Este plan ordena refactorizaciones posteriores. La rama de diseño contiene únicamente documentación. La ejecución requiere revisiones de esquema, datos y comportamiento en una base de ensayo PostgreSQL 16 con datos representativos anonimizados o sintéticos.

## 1. Core, Taxonomía y Usuarios

**Responsables**. chriistmas (#26 y #27) y Fllosam (#30). Taxonomía es proveedor de C04 para el desacople de Usuarios. El alcance compartido se coordina con Cristhianepcc (#33).

| Cambios y dependencias | Datos y riesgos | Criterios de aceptación |
| --- | --- | --- |
| Abrir C01–C04 y preparar la composición de portada y moderación. Portada y panel aún pueden usar una fachada de transición de Convocatorias. Core entrega configuración a través de funciones y deja de consultar módulos de negocio desde su capa de configuración. | Core conserva tablas, claves y fallbacks. Riesgo de sustituir un parámetro ausente o inválido por un valor distinto. Mantener el tratamiento actual y caracterizar valores configurados y ausentes. | Paridad de reglas, permisos del panel y consultas de portada. Las funciones de configuración se prueban aisladamente. Se conservan rutas, comandos y formularios del Admin. |
| Abrir C05–C07 y adaptar el alta de talento, preferencias e Integraciones a C04 y C16. Dejar listo el contrato de perfil para Matching y de destinatario para Notificaciones. | Conservar IDs y nulos de carrera principal. Crear relación hija de preferencias con par único perfil/carrera_id. Copiar preferencias, activar lectura por ID y conservar referencias a carreras inactivas que ya existían. Riesgo de omitir preferencias duplicadas por error de normalización o bloquear altas antiguas. | Se preserva el conjunto exacto de pares, la cuenta asociada, consentimiento, fuente y slug público. Se prueban primer ingreso con y sin padrón, protección de carrera principal, credencial privada y perfiles incompletos. El endpoint de DNI existente pasa sus pruebas. |

**Salida de etapa.** Matching y Convocatorias pueden consumir configuración y Taxonomía por contrato. Los consumidores históricos de perfil siguen funcionando durante la transición. La composición conserva los resultados del panel y portada mientras se completan C12 y C13.

## 2. Convocatorias y Matching

**Responsables**. luissfernando (#28 y #29) y Cristhianepcc (#32). rcenaov aporta de forma anticipada el contrato de lectura C08 desde Empresas, requerido antes de migrar la relación empresa. JPostigo48 prepara el adaptador de aviso C15 para que la composición pueda sustituir el hook sin interrumpir moderación.

| Cambios y dependencias | Datos y riesgos | Criterios de aceptación |
| --- | --- | --- |
| Separar reglas y consultas de Convocatorias. Publicar C09–C13. Cambiar configuración a C02 y obtener empresa y catálogo por C08/C04. Preparar el formulario público de presentación y un punto de entrada temporal para las vistas de Empresa, cuyo traslado final corresponde a la etapa 3. | Reutilizar empresa_id si el DDL y el estado de Django lo permiten. Conservar referencias obligatorias y la protección de empresa. Copiar la M2M a un vínculo propio de carreras objetivo. Mantener estado, publicación, transparencia, comentarios y fechas de cada convocatoria. | Igualdad de IDs y vínculos antes/después. Los controles de permiso, transparencia, revisión, filtro de vigencia y operaciones de guardado/postulación mantienen sus resultados acordados. La composición usa las proyecciones para la bandeja y portada. |
| Cambiar Matching a C01, C06 y C09. Pasar el enriquecimiento del detalle, historial y dashboard a composición. Trasladar la coordinación observación→aviso al ensamblaje cuando C15 esté disponible. | Matching no crea tablas. El orden de ranking, la distinción nulo/ausente y las consultas por lote son riesgos principales. Si se aprueba convertir InteraccionConvocatoria.usuario a ID, conservar unicidad (usuario, convocatoria, tipo), historial y cascada de cuenta. | Comparar feed, chips, puntaje y alcance para los mismos datos históricos, incluidos empates, vencimientos, perfiles sin carrera principal, silencios y frecuencia de consultas. Verificar que Convocatorias carezca de dependencias de Matching o de Notificaciones en sus capas internas al cerrar esta etapa. |

**Salida de etapa.** Los consumidores pueden comparar resultados vía los contratos nuevos mientras se reemplazan adaptadores transitorios. Las regresiones de detalle y del aviso de observación se prueban conjuntamente. El guard de la edición HTML y el momento de persistencia de un envío inválido requieren acuerdo explícito antes de cambiar el comportamiento.

## 3. Empresas y Notificaciones

**Responsables**. rcenaov (#25) y JPostigo48 (#31).

| Cambios y dependencias | Datos y riesgos | Criterios de aceptación |
| --- | --- | --- |
| Cambiar las vistas de Empresa para usar C10. El panel combina C08, C12 y C14 en composición. Mantener el registro atómico con C05. | C08 ya existe desde la etapa 2. Si se aprueba pasar Reclutador.usuario a ID, conservar empresa_id, usuario_id, unicidad del vínculo y comportamiento de borrado. Riesgo de diferenciar incorrectamente empresa activa, pendiente o referencial. | Una empresa pendiente ve el panel limitado. El registro sigue rechazando RUC duplicado. Alta, corrección/reenvío y métricas mantienen paridad. Una empresa ajena no puede editar una convocatoria propia de otro reclutador. Las vistas de Empresas ya no importan internals de Convocatorias. |
| Cambiar búsqueda de destinatarios a C07 y resumen a C14. Consolidar C15 en el flujo de moderación. Ajustar comando institucional, contexto global y administración al acceso por ID. | Copiar cada par resumen_id/convocatoria_id a una tabla hija de Notificaciones. Conservar log, timestamps y todas las asociaciones existentes. Si se aprueba, convertir las referencias de notificación y resumen a cuenta, preservando cascada y aislamiento. Mantener la semántica de exclusión por IDs ya enviados. | Pruebas de aviso al observar, omisión sin reclutador, permisos y marcado en buzones, comunicados, silencios, frecuencia ninguna, resumen vacío, log y deduplicación. Verificar fallo de correo y distinción entre entrega y registro. El resumen conserva selección, orden y contenido para datos equivalentes. |

**Salida de etapa.** El acceso a otros módulos se limita al Context Map. Los puntos de entrada de Django y los comandos mantienen sus contratos de uso. Las fichas y agregados no exponen información privada en la vista de empresa.

## 4. Validación integral

**Responsables**. Cada asignado valida su issue. Cristhianepcc coordina la trazabilidad de #33 y los escenarios de Matching de #32.

1. Ejecutar pruebas de contratos unitarios, integración PostgreSQL y pruebas funcionales existentes en ámbitos afectados. Verificar login y roles, perfil, taxonomía, publicación/moderación, detalle/feed, empresa y notificaciones. Comparar consultas y resultados con una base de referencia.
2. Probar migración desde una base existente con asociaciones activas e inactivas, nulos, uniones y logs de resumen. Probar también base vacía desde el historial completo. Revisar el plan SQL, el estado de migraciones y el comportamiento de Admin. Verificar recuperación o reversión antes de retirar las estructuras anteriores.
3. Validar el recorrido de Django, reportes y Quality Gate mediante el pipeline Jenkins durante la fase de implementación. La definición local incluye checkout, construcción, PostgreSQL, pruebas unitarias y funcionales, cobertura y SonarQube. Aplican los criterios #25–#32. No se ejecuta Jenkins ni se construye la imagen como parte de este bloque de diseño. [Jenkinsfile](../../Jenkinsfile).
4. Repetir las verificaciones del endpoint de DNI. La [suite de Postman](../postman/README.md) permite ejecutar sus escenarios existentes. Los 65 casos del futuro v1 entran en la validación HTTP al implementar los controladores y JWT en #34.
5. Verificar imports nuevos con una lista permitida extraída del Context Map. Auditar módulos ORM, consultas inversas, seeds, ModelForms y Admin, además de las vistas. Comprobar que el cambio no mueve datos, tablas o reglas fuera de su propietario. Revisar [trazabilidad](trazabilidad.md) con cada responsable antes de dar por terminada la refactorización.

## Corte y rollback aplicables en las etapas con datos

| Paso | Comprobación operativa |
| --- | --- |
| **Caracterizar** | Capturar conteo total y por propietario, pares ordenados, nulos y huérfanos de cada relación. Localizar borrados por Admin, cascadas y escrituras desde seeds. Probar que los fallbacks configurables se reproducen. |
| **Expandir** | Añadir cambios compatibles con la versión anterior. Para nuevas tablas hijas, conservar el historial y crear índices y restricciones. Para FK reutilizadas, comprobar exactamente el schema SQL y el estado de Django. En tablas grandes, decidir si conviene añadir una FK nueva con NOT VALID y luego VALIDATE CONSTRAINT según bloqueo y tamaño medidos. |
| **Rellenar y conciliar** | Copiar relaciones con modelos históricos, respetando transacciones y unicidad. Repetir la copia con reconciliación si hay tráfico y sostener las escrituras paralelas en la misma transacción. Alternativa para ventanas pequeñas: detener temporalmente las escrituras de esa operación durante la copia y cambio. Verificar diferencias en ambos sentidos de los pares, conteos, huérfanos y nulos. |
| **Cambiar lecturas y escrituras** | Activar los lectores nuevos después de validar y sincronizar. Comparar resultados de todos los recorridos descritos en las etapas. Mantener compatibilidad de esquema y las dos representaciones durante la ventana de reversión. Ante discrepancia, volver a los lectores/escritores anteriores antes de reabrir tráfico y determinar la causa. |
| **Retirar** | Tras aprobar paridad y restauración, retirar las asociaciones navegables o tablas antiguas en una migración posterior. Conservar el respaldo probado y los registros de conciliación. Si se elimina el soporte reversible después del corte, la recuperación pasa por restaurar los datos validados. |

## Decisiones para ratificación

- Confirmar el ownership de moderación de Convocatorias y el alcance de Core como config-as-data y composición histórica de pantallas. Alinear la clasificación COR-02–05 del Bloque 1 al implementar los adaptadores.
- Acordar si se conserva la limpieza de vínculos de carrera por borrado o se protege cualquier referencia según CA-5. Mientras se resuelve, mantener PROTECT en carrera principal y semántica de limpieza en uniones.
- Confirmar si la operación de observar debe ser atómica con el aviso in-app y que la ausencia de reclutador sea un resultado válido. Mantener el envío de correo fuera de ese límite.
- Confirmar en qué entrega se convierten las referencias operativas a la cuenta Django y cómo se conserva la cascada y la administración. También acordar qué cambios del flujo HTML merecen una decisión funcional aparte de la paridad en la refactorización.
