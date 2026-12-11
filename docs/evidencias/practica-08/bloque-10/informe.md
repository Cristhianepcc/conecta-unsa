# Bloque 10 · Paridad del frontend sobre REST

La rama `refactor/frontend-paridad-visual` amplía las proyecciones de la API para que el frontend independiente muestre los datos de las vistas Django. La referencia de presentación es `66053b2`. La referencia funcional de partida es `4b11ab3`.

## Contratos y decisiones

| Operación | Cambio |
| --- | --- |
| AUTH-01, AUTH-02, USR-01 | La cuenta autenticada incorpora el nombre visible para cabecera, saludo e inicial. |
| COR-01, MAT-01, CON-01, CON-06, CON-07 | Las convocatorias muestran logo y banner de empresa, fecha de creación y publicación, cierre y bandas autorizadas. El detalle indica si el medio de postulación vigente es correo o web. CON-04 entrega el destino efectivo. |
| CON-06, CON-07 | Matching evalúa el lote de candidatas guardadas o visitadas con el perfil del usuario. La selección incluye las caducadas propias. Las lecturas conservan las interacciones y su orden. CON-01 permite volver a una caducada cuando el egresado ya la visitó o guardó. |
| EMP-04 | El panel propio incorpora la observación y todos los criterios de transparencia por convocatoria. |
| CON-08 | `GET /api/v1/convocatorias/{id}/edicion/` devuelve la ficha autorizada, incluido contacto, destino y comentario. Aplica el ámbito de la empresa propietaria. |
| CON-09 | `POST /api/v1/convocatorias/transparencia/` aplica una entrada parcial en memoria. Usa los pesos de Core y las reglas de Convocatorias. Devuelve puntaje, nivel, ocho criterios configurables y requisitos pendientes del formulario, incluida la decisión de visibilidad salarial. El envío sigue pasando por CON-02 o CON-03 y sus validaciones de publicación. |
| USR-08 | La constancia consentida muestra código, alta, año de cada logro visible y estado real de la identidad. La fecha de cotejo se registra en los flujos de alta verificados. La migración deja vacía la fecha de verificaciones anteriores sin registro temporal. La revocación y desactivación de la cuenta retiran la publicación. |
| COR-03 | Moderación recibe RUC, razón social, estado y URLs de la empresa. Las coincidencias se muestran con título, estado, fecha y similitud reales. |

Las proyecciones administrativas y empresariales se delimitan por rol y propiedad. Los resúmenes públicos omiten bandas confidenciales, contacto, destino, comentarios privados y razón social legal separada. La constancia pública respeta el opt-in del perfil y la visibilidad individual de cada logro. El frontend conserva el canje institucional con CSRF y el cliente JWT del repositorio.

El inventario comprende 35 operaciones. [Inventario comprobado](operaciones-rest.md) · [Contrato por operación](../../../api/contratos-v1.md) · [OpenAPI](../../../openapi.yaml) · [Contratos internos](../../../architecture/contratos-internos.md)

## Evidencias

- [Matriz de 19 pantallas y verificación de datos](matriz.md)
- [Comparaciones de escritorio y móvil](comparacion-visual.md)
- [Validaciones y resultados](validaciones.md)
- [Revisión local](revision.md)
