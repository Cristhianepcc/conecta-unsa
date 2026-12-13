# Práctica 08 · Issue #35 · Responsable asignado: JPostigo48
@implementado @matching
Feature: Feed personalizado
  Módulo Matching. Contrato REST v1 implementado.

  Scenario: [MAT-01] Filtrar por elegibilidad y vigencia
    Given un egresado con una convocatoria de empleo que califica, una publicada vencida y una vigente de tipo no elegible
    When se envía GET /api/v1/matching/feed/
    Then la respuesta tiene estado HTTP 200
    And el feed incluye la elegible y excluye las convocatorias vencida y no elegible
    And cada oportunidad incorpora el banner y la fecha de publicación cuando estén disponibles

  Scenario: [MAT-01] Ordenar por transparencia
    Given un egresado con al menos dos convocatorias de empleo elegibles y distintos porcentajes de transparencia
    When se envía GET /api/v1/matching/feed/?tipo=empleo&orden=transparencia
    Then la respuesta tiene estado HTTP 200
    And los empleos se ordenan por transparencia descendente

  Scenario: [MAT-01] Denegar el feed a un reclutador
    Given un reclutador autenticado
    When se envía GET /api/v1/matching/feed/
    Then la respuesta tiene estado HTTP 403
    And el error indica que el rol no puede consultar el feed

  Scenario: [MAT-01] Validar el parámetro de orden
    Given un egresado autenticado que pide un orden inexistente
    When se envía GET /api/v1/matching/feed/?orden=sin_orden
    Then la respuesta tiene estado HTTP 400
    And la validación identifica el parámetro orden
