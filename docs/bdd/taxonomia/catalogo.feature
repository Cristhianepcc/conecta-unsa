# Práctica 08 · Issue #35 · Responsable asignado: JPostigo48
@pendiente @taxonomia
Feature: Catálogo académico
  Módulo Taxonomía. Contrato REST v1 pendiente de implementación.

  Scenario: [TAX-01] Listar la taxonomía vigente
    Given una sesión API válida y un catálogo con una carrera activa y otra inactiva que pertenece a un grupo afín
    When se envía GET /api/v1/taxonomia/
    Then la respuesta tiene estado HTTP 200
    And se devuelve la jerarquía académica y se excluye la carrera inactiva de las carreras y grupos

  Scenario: [TAX-01] Requerir autenticación para consultar el catálogo
    Given un cliente sin JWT
    When se envía GET /api/v1/taxonomia/
    Then la respuesta tiene estado HTTP 401
    And el error indica que falta autenticación
