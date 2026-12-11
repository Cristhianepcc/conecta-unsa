# Práctica 08 · Issue #35 · Responsable asignado: JPostigo48
@implementado @usuarios
Feature: Acceso a CONECTA UNSA
  Módulo Autenticación y Usuarios. Contrato REST v1 implementado.

  Scenario: [AUTH-01] Autenticar una cuenta de empresa
    Given un reclutador vinculado a una empresa de prueba con credenciales válidas
    When se envía POST /api/v1/auth/empresa/ con el siguiente JSON
      """
      {"username":"{{reclutador_usuario}}","password":"{{reclutador_password}}"}
      """
    Then la respuesta tiene estado HTTP 200
    And se emiten access y refresh JWT y se informa el rol de reclutador

  Scenario: [AUTH-01] Rechazar una contraseña incorrecta
    Given un reclutador de prueba y una contraseña que no corresponde a la cuenta
    When se envía POST /api/v1/auth/empresa/ con el siguiente JSON
      """
      {"username":"{{reclutador_usuario}}","password":"PasswordBDDIncorrecta2026"}
      """
    Then la respuesta tiene estado HTTP 401
    And el error indica credenciales inválidas

  Scenario: [AUTH-02] Canjear una sesión institucional
    Given un egresado de prueba autenticado mediante Google/allauth con sesión y CSRF vigentes
    When se envía POST /api/v1/auth/institucional/
    Then la respuesta tiene estado HTTP 200
    And se emiten tokens para la identidad institucional con rol egresado

  Scenario: [AUTH-02] Rechazar el canje sin sesión
    Given un cliente sin sesión de Django
    When se envía POST /api/v1/auth/institucional/
    Then la respuesta tiene estado HTTP 401
    And el error indica que falta autenticación

  Scenario: [AUTH-02] Rechazar el canje sin CSRF
    Given un egresado de prueba con sesión institucional y sin token CSRF
    When se envía POST /api/v1/auth/institucional/
    Then la respuesta tiene estado HTTP 403
    And el error indica que se denegó el canje

  Scenario: [AUTH-03] Renovar y rotar los tokens
    Given un refresh vigente que todavía no se ha utilizado
    When se envía POST /api/v1/auth/refresh/ con el siguiente JSON
      """
      {"refresh":"{{refresh_renovacion}}"}
      """
    Then la respuesta tiene estado HTTP 200
    And se devuelven un access y un refresh distinto del enviado

  Scenario: [AUTH-03] Rechazar un refresh rotado
    Given un refresh de prueba que ya fue usado para renovar los tokens
    When se envía POST /api/v1/auth/refresh/ con el siguiente JSON
      """
      {"refresh":"{{refresh_rotado}}"}
      """
    Then la respuesta tiene estado HTTP 401
    And el error indica que el refresh es inválido

  Scenario: [AUTH-04] Cerrar la sesión API
    Given un refresh válido emitido para la sesión que se desea finalizar
    When se envía POST /api/v1/auth/logout/ con el siguiente JSON
      """
      {"refresh":"{{refresh_cierre}}"}
      """
    Then la respuesta tiene estado HTTP 204
    And la revocación se confirma con un cuerpo vacío

  Scenario: [USR-01] Identificar a un egresado autenticado
    Given un JWT de un egresado con perfil completo
    When se envía GET /api/v1/usuarios/me/
    Then la respuesta tiene estado HTTP 200
    And se informa su identidad, su rol y el destino del dashboard
    And la identidad incluye el nombre visible de su cuenta

  Scenario: [USR-01] Requerir autenticación para leer la cuenta
    Given un cliente sin JWT
    When se envía GET /api/v1/usuarios/me/
    Then la respuesta tiene estado HTTP 401
    And el error indica que falta autenticación

  Scenario: [AUTH-05] Denegar el acceso demo fuera del entorno habilitado
    Given un despliegue con el acceso demo deshabilitado
    When se envía POST /api/v1/auth/demo/ con el siguiente JSON
      """
      {"rol":"admin","password":"valor-sintetico-de-prueba"}
      """
    Then la respuesta tiene estado HTTP 404
    And el recurso no está disponible y no emite tokens
