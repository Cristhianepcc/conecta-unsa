# Práctica 08 · Issue #35 · Responsable asignado: JPostigo48
@implementado @core
Feature: Datos de portada
  Módulo Core y administración. Contrato REST v1 implementado.

  Scenario: [COR-01] Exponer portada sin autenticación
    Given un visitante anónimo y datos locales de portada
    When se envía GET /api/v1/inicio/
    Then la respuesta tiene estado HTTP 200
    And la respuesta contiene métricas, categorías y hasta seis convocatorias destacadas
    And la proyección incluye marca gráfica y fecha de creación sin exponer el RUC
