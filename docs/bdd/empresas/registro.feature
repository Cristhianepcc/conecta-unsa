# Práctica 08 · Issue #35 · Responsable asignado: JPostigo48
@pendiente @empresas
Feature: Registro de empresa
  Módulo Empresas. Contrato REST v1 pendiente de implementación.

  Scenario: [EMP-01] Registrar una empresa y su reclutador
    Given un RUC sintético de once dígitos y un nombre de usuario de prueba disponibles
    When se envía POST /api/v1/empresas/ con el siguiente JSON
      """
      {"empresa":{"ruc":"{{ruc_nuevo}}","razon_social":"Empresa Sintética BDD"},"reclutador":{"username":"{{reclutador_nuevo}}","password1":"{{password_registro}}","password2":"{{password_registro}}","nombres":"Nombre de prueba","ap_paterno":"Apellido de prueba"}}
      """
    Then la respuesta tiene estado HTTP 201
    And se devuelve la empresa pendiente, con publicación inhabilitada y sin los datos privados del reclutador

  Scenario: [EMP-01] Rechazar un RUC con formato inválido
    Given datos de registro de prueba con un RUC de tres dígitos
    When se envía POST /api/v1/empresas/ con el siguiente JSON
      """
      {"empresa":{"ruc":"042","razon_social":"Empresa Sintética BDD"},"reclutador":{"username":"{{reclutador_nuevo}}","password1":"{{password_registro}}","password2":"{{password_registro}}","nombres":"Nombre de prueba","ap_paterno":"Apellido de prueba"}}
      """
    Then la respuesta tiene estado HTTP 400
    And la validación identifica empresa.ruc
