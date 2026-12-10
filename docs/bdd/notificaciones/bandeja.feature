# Práctica 08 · Issue #35 · Responsable asignado: JPostigo48
@pendiente @notificaciones
Feature: Buzón y confirmación de lectura
  Módulo Notificaciones. Contrato REST v1 pendiente de implementación.

  Scenario: [NOT-01] Consultar el buzón propio
    Given un usuario con una notificación propia no leída y otra notificación que pertenece a una cuenta distinta
    When se envía GET /api/v1/notificaciones/
    Then la respuesta tiene estado HTTP 200
    And el buzón contiene la propia aún no leída y excluye la ajena

  Scenario: [NOT-01] Leer comunicados institucionales
    Given un usuario con un comunicado general y una notificación operativa propios
    When se envía GET /api/v1/notificaciones/?canal=institucionales
    Then la respuesta tiene estado HTTP 200
    And el canal contiene solo el tipo general

  Scenario: [NOT-02] Marcar como leída solo una notificación propia
    Given un usuario con una notificación propia y otra ajena, ambas sin leer
    When se envía PATCH /api/v1/notificaciones/lectura/ con el siguiente JSON
      """
      {"ids":[{{not_propia_id}},{{not_ajena_id}}]}
      """
    Then la respuesta tiene estado HTTP 200
    And el resultado informa exactamente una actualización y devuelve el nuevo contador

  Scenario: [NOT-02] Requerir autenticación para actualizar el buzón
    Given un cliente sin JWT
    When se envía PATCH /api/v1/notificaciones/lectura/ con el siguiente JSON
      """
      {}
      """
    Then la respuesta tiene estado HTTP 401
    And el error indica que falta autenticación
