# Práctica 08 · Issue #35 · Responsable asignado: JPostigo48
@implementado @usuarios
Feature: Perfil y credenciales de talento
  Módulo Autenticación y Usuarios. Contrato REST v1 implementado.

  Scenario: [USR-02] Consultar el perfil de talento
    Given un egresado autenticado con un perfil de talento
    When se envía GET /api/v1/usuarios/me/perfil/
    Then la respuesta tiene estado HTTP 200
    And se devuelven la completitud y las credenciales del propio perfil sin el campo DNI

  Scenario: [USR-03] Completar el perfil con datos autodeclarados
    Given un egresado en primer ingreso, una carrera activa y los dos consentimientos otorgados
    When se envía PUT /api/v1/usuarios/me/perfil/ con el siguiente JSON
      """
      {"carrera_id":{{carrera_activa_id}},"estado_academico":"egresado","consentimiento_datos":true,"consentimiento_matching":true}
      """
    Then la respuesta tiene estado HTTP 200
    And el perfil guarda la carrera declarada y queda con identidad sin verificar

  Scenario: [USR-03] Exigir consentimiento para matching
    Given un egresado en primer ingreso que no ha autorizado el matching
    When se envía PUT /api/v1/usuarios/me/perfil/ con el siguiente JSON
      """
      {"carrera_id":{{carrera_activa_id}},"estado_academico":"egresado","consentimiento_datos":true,"consentimiento_matching":false}
      """
    Then la respuesta tiene estado HTTP 400
    And la validación identifica el consentimiento para matching

  Scenario: [USR-04] Guardar preferencias de convocatorias
    Given un egresado autenticado que prefiere empleo y silencia becas
    When se envía PATCH /api/v1/usuarios/me/preferencias/ con el siguiente JSON
      """
      {"tipos_preferidos":["empleo"],"categorias_silenciadas":["beca"],"frecuencia":"quincenal"}
      """
    Then la respuesta tiene estado HTTP 200
    And el perfil devuelve los tipos y la frecuencia elegidos

  Scenario: [USR-04] Rechazar preferencias contradictorias
    Given un egresado que intenta preferir y silenciar empleo a la vez
    When se envía PATCH /api/v1/usuarios/me/preferencias/ con el siguiente JSON
      """
      {"tipos_preferidos":["empleo"],"categorias_silenciadas":["empleo"]}
      """
    Then la respuesta tiene estado HTTP 400
    And la validación identifica la lista de categorías silenciadas

  Scenario: [USR-05] Registrar una credencial autodeclarada
    Given un egresado autenticado que declara un taller sin hacerlo público
    When se envía POST /api/v1/usuarios/me/credenciales/ con el siguiente JSON
      """
      {"tipo":"taller","detalle":"Taller sintético BDD","visible_para_empresas":false}
      """
    Then la respuesta tiene estado HTTP 201
    And la credencial devuelve un ID y su fuente es autodeclarado

  Scenario: [USR-06] Eliminar una credencial propia autodeclarada
    Given un egresado autenticado propietario de una credencial autodeclarada
    When se envía DELETE /api/v1/usuarios/me/credenciales/{{credencial_propia_id}}/
    Then la respuesta tiene estado HTTP 204
    And la eliminación se confirma con un cuerpo vacío

  Scenario: [USR-06] Proteger una credencial verificada
    Given un egresado autenticado cuya credencial fue verificada institucionalmente
    When se envía DELETE /api/v1/usuarios/me/credenciales/{{credencial_verificada_id}}/
    Then la respuesta tiene estado HTTP 403
    And el error indica que no puede eliminar la credencial

  Scenario: [USR-06] Ocultar una credencial ajena
    Given un egresado autenticado y una credencial de otro perfil
    When se envía DELETE /api/v1/usuarios/me/credenciales/{{credencial_ajena_id}}/
    Then la respuesta tiene estado HTTP 404
    And el error informa que la credencial no se encontró

  Scenario: [USR-07] Activar la credencial pública
    Given un egresado autenticado cuya credencial pública está inactiva
    When se envía PUT /api/v1/usuarios/me/credencial-publica/ con el siguiente JSON
      """
      {"activa":true}
      """
    Then la respuesta tiene estado HTTP 200
    And la credencial queda activa con un slug público

  Scenario: [USR-07] Revocar la credencial pública
    Given un egresado autenticado cuya credencial pública está activa y tiene un slug conocido
    When se envía PUT /api/v1/usuarios/me/credencial-publica/ con el siguiente JSON
      """
      {"activa":false}
      """
    Then la respuesta tiene estado HTTP 200
    And la credencial queda inactiva y conserva su slug

  Scenario: [USR-08] Leer una credencial pública activa
    Given un slug compartido correspondiente a un perfil activo con una credencial visible y una oculta
    When se envía GET /api/v1/usuarios/credenciales-publicas/{{credencial_publica_slug}}/
    Then la respuesta tiene estado HTTP 200
    And la respuesta contiene solo la credencial visible, omite el DNI y solicita a los buscadores que no la indexen
    And incluye código, fecha de alta y año del logro e informa que el perfil es autodeclarado

  Scenario: [USR-08] Ocultar una credencial pública revocada
    Given un slug que pertenece a un perfil cuya publicación fue revocada
    When se envía GET /api/v1/usuarios/credenciales-publicas/{{credencial_revocada_slug}}/
    Then la respuesta tiene estado HTTP 404
    And el error indica que la credencial pública no se encontró
