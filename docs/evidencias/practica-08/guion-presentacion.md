# Guion de presentación · Semana 2

**Duración sugerida de 7 minutos.** Abre los [diagramas](README.md#diagramas), el [resumen de Newman](newman-resumen.json) y la [demostración](demo-reproducible.md).

| Tiempo | Qué explicar y mostrar |
| --- | --- |
| 0:00–0:50 | Había un ciclo entre el detalle de Convocatorias y Matching. Empresas importaba el flujo interno de Convocatorias y varias apps navegaban relaciones ORM de otras. Señala el ciclo en el [diagrama anterior](diagramas/dependencias-antes.svg). |
| 0:50–1:40 | DDD llevó a siete contextos, datos con propietario, una capa anticorrupción para el padrón y 16 contratos. Abre el [Context Map](diagramas/context-map.svg) y sigue `Matching → C09 → Convocatorias`. |
| 1:40–2:35 | Muestra `aplicacion/`, `dominio/`, `infraestructura/`, los adaptadores Django y `conecta_unsa/composicion/`. El flujo HTML sigue en un único despliegue. |
| 2:35–3:40 | Abre el detalle y el feed. El detalle usa C11 y C14 en composición. Matching recibe proyecciones y sus políticas no consultan Django. |
| 3:40–4:40 | Explica cómo las tres migraciones reutilizaron tablas y conservaron IDs, asociaciones y restricciones. Muestra la observación administrativa y la prueba que revierte el estado si falla el aviso. |
| 4:40–5:40 | Abre la evidencia de PostgreSQL, Selenium y Newman. El `400` para DNI inválido es la respuesta esperada de una aserción aprobada. Presenta Jenkins y Quality Gate como validaciones pendientes. |
| 5:40–6:35 | Recorre los aportes por integrante y sus PR. Distingue responsabilidad del issue de autoría efectiva registrada por Git. |
| 6:35–7:00 | Semana 3 aborda las 33 operaciones REST v1, JWT, OpenAPI y la separación del frontend según su alcance. Los 65 requests de las rutas futuras quedan pendientes de implementación. |

## Antes y después en el código

### Ciclo Convocatorias–Matching

Antes, `apps/matching/services.py` obtenía los datos mediante el modelo de Convocatorias. El detalle llamaba a Matching desde una vista de esa app. [Matching anterior](https://github.com/Cristhianepcc/conecta-unsa/blob/1884330262ac9e8df9fee23f39fecfcffe761925/apps/matching/services.py) · [Detalle anterior](https://github.com/Cristhianepcc/conecta-unsa/blob/1884330262ac9e8df9fee23f39fecfcffe761925/apps/convocatorias/views.py)

Antes, en `apps/matching/services.py`.

~~~python
from apps.core.models import ReglaElegibilidad
from apps.convocatorias.models import ESTADO_PUBLICADA, Convocatoria
~~~

Después, en `apps/matching/aplicacion/recomendaciones.py`.

~~~python
from apps.convocatorias.aplicacion.consultas import FichaConvocatoria, candidatas_vigentes
from apps.usuarios.aplicacion.contratos import perfil_matching, talentos_por_carrera_y_estado
~~~

El import actual pertenece a `apps/matching/aplicacion/recomendaciones.py`. La composición del detalle está en `conecta_unsa/composicion/convocatoria.py`. [Separación del detalle](https://github.com/Cristhianepcc/conecta-unsa/commit/47a248d) · [Matching por contratos](https://github.com/Cristhianepcc/conecta-unsa/commit/0d0b4d6) · [Alcance por lote](https://github.com/Cristhianepcc/conecta-unsa/commit/10ce1e6)

### Historial de notificaciones

Antes, `ResumenSemanalLog.convocatorias` era una relación `ManyToManyField` hacia Convocatorias. El vínculo actual usa `convocatoria_id = models.BigIntegerField(db_index=True)` en `ConvocatoriaEnviada` y conserva la tabla histórica y su clave foránea. [Modelo anterior](https://github.com/Cristhianepcc/conecta-unsa/blob/1884330262ac9e8df9fee23f39fecfcffe761925/apps/notificaciones/models.py#L41) · [Historial por ID](https://github.com/Cristhianepcc/conecta-unsa/commit/d60f87d)

## Aportes asignados

| Integrante | Punto de exposición |
| --- | --- |
| chriistmas | Configuración operativa, Core y composición de la portada. PR #39 y #47. |
| Fllosam | Identidad, perfiles y conservación de las carreras por ID. PR #40. |
| luissfernando | Propiedad, publicación, moderación y detalle de Convocatorias. PR #43 y #48. |
| rcenaov | Proyección de Empresas, alta atómica y panel/editor. PR #41 y #45. |
| JPostigo48 | Avisos, historial, BDD y Postman. PR #37, #42 y #46. |
| Cristhianepcc | Context Map, Matching, alcance y co-responsabilidad de BDD. PR #37, #38, #44 y #47. |
