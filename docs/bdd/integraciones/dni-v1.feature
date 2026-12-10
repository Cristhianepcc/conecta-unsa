# Práctica 08 · Issue #35 · Responsable asignado: JPostigo48
@pendiente @integraciones
Feature: Validación de identidad académica v1
  Módulo Integraciones. Contrato REST v1 pendiente de implementación.

  Scenario: [INT-01] Confirmar una identidad académica con JWT
    Given un egresado autenticado con JWT y un DNI sintético con coincidencia y carrera activa en el padrón de prueba
    When se envía GET /api/v1/integraciones/validar-dni/?dni={{dni_validado}}
    Then la respuesta tiene estado HTTP 200
    And el resultado indica identidad validada, una carrera y fuente UNSA

  Scenario: [INT-01] Validar el formato del DNI en v1
    Given un egresado autenticado con JWT y un valor de DNI no numérico
    When se envía GET /api/v1/integraciones/validar-dni/?dni={{dni_invalido}}
    Then la respuesta tiene estado HTTP 400
    And la validación identifica el parámetro dni

  Scenario: [INT-01] Denegar el padrón v1 a un reclutador
    Given un reclutador autenticado con JWT y un DNI sintético de prueba
    When se envía GET /api/v1/integraciones/validar-dni/?dni={{dni_no_encontrado}}
    Then la respuesta tiene estado HTTP 403
    And el error indica que el rol carece de permiso
