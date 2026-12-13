# Práctica 08 · Issue #35 · Responsable asignado: JPostigo48
# Evidencia histórica del adaptador retirado. La aceptación vigente usa INT-01.
@existente @integraciones
Feature: Validación de DNI existente
  Módulo Integraciones. Contrato que usa el backend actual.

  Scenario: [INT-LEG] Rechazar un DNI con formato inválido
    Given una sesión Django autenticada y un DNI sintético de prueba con menos de ocho dígitos o caracteres no numéricos
    When se envía GET /api/validar-dni/?dni={{dni_invalido}}
    Then la respuesta tiene estado HTTP 400
    And el JSON directo devuelve estado formato_invalido y el mensaje de ocho dígitos

  Scenario: [INT-LEG] Redirigir al login sin sesión
    Given un cliente sin sesión de Django y un DNI sintético de ocho dígitos
    When se envía GET /api/validar-dni/?dni={{dni_no_encontrado}}
    Then la respuesta tiene estado HTTP 302
    And la cabecera Location lleva al login y conserva la URL de validación como destino de retorno

  Scenario: [INT-LEG] Informar un DNI sin coincidencia en el padrón
    Given una sesión Django autenticada y un DNI sintético de ocho dígitos ausente del padrón
    When se envía GET /api/validar-dni/?dni={{dni_no_encontrado}}
    Then la respuesta tiene estado HTTP 200
    And el JSON directo contiene solo el estado no_encontrado

  Scenario: [INT-LEG] Reconocer un DNI del padrón de prueba
    Given una sesión Django autenticada y un DNI sintético asociado a una carrera activa en el padrón de prueba
    When se envía GET /api/validar-dni/?dni={{dni_validado}}
    Then la respuesta tiene estado HTTP 200
    And el JSON directo devuelve la coincidencia, la carrera activa, el estado académico y fuente UNSA

  Scenario: [INT-LEG] Rechazar un método distinto de GET
    Given una sesión Django autenticada
    When se envía HEAD /api/validar-dni/
    Then la respuesta tiene estado HTTP 405
    And la cabecera Allow declara únicamente GET
