# Práctica 08 · Issue #35 · Responsable asignado: JPostigo48
@implementado @convocatorias
Feature: Detalle e interacciones con convocatorias
  Módulo Convocatorias. Contrato REST v1 implementado.

  Scenario: [CON-01] Leer una convocatoria publicada
    Given un egresado autenticado y una convocatoria publicada y vigente
    When se envía GET /api/v1/convocatorias/{{conv_publicada_id}}/
    Then la respuesta tiene estado HTTP 200
    And se devuelve su detalle, estado y compatibilidad

  Scenario: [CON-01] Responder por una convocatoria inexistente
    Given un egresado autenticado y un ID de convocatoria inexistente
    When se envía GET /api/v1/convocatorias/{{id_inexistente}}/
    Then la respuesta tiene estado HTTP 404
    And el error indica que la convocatoria no se encontró

  Scenario: [CON-04] Obtener el medio externo de postulación
    Given un egresado autenticado y una convocatoria publicada y vigente con URL externa de prueba
    When se envía POST /api/v1/convocatorias/{{conv_publicada_id}}/postulacion/
    Then la respuesta tiene estado HTTP 200
    And se devuelve el destino configurado por la empresa

  Scenario: [CON-04] Bloquear la postulación al vencer
    Given un egresado autenticado y una convocatoria publicada con fecha límite anterior a hoy
    When se envía POST /api/v1/convocatorias/{{conv_vencida_id}}/postulacion/
    Then la respuesta tiene estado HTTP 409
    And el error indica conflicto con el estado de la convocatoria

  Scenario: [CON-05] Mantener guardada una convocatoria ya guardada
    Given un egresado que ya guardó una convocatoria visible
    When se envía PUT /api/v1/convocatorias/{{conv_guardada_id}}/guardado/ con el siguiente JSON
      """
      {"guardada":true}
      """
    Then la respuesta tiene estado HTTP 200
    And el mismo ID sigue marcado como guardado

  Scenario: [CON-06] Listar las guardadas propias
    Given un egresado con una convocatoria guardada y una segunda guardada únicamente por otro usuario
    When se envía GET /api/v1/convocatorias/guardadas/
    Then la respuesta tiene estado HTTP 200
    And la lista incluye la guardada propia y excluye la guardada ajena

  Scenario: [CON-07] Consultar el historial de visitas
    Given un egresado con una convocatoria publicada visitada previamente
    When se envía GET /api/v1/convocatorias/historial/
    Then la respuesta tiene estado HTTP 200
    And el historial incluye esa convocatoria una sola vez

  Scenario: [CON-06] Mostrar afinidad de una guardada fuera del feed
    Given un egresado que guardó una convocatoria luego caducada
    When se envía GET /api/v1/convocatorias/guardadas/
    Then la respuesta tiene estado HTTP 200
    And la convocatoria caducada conserva su afinidad y su estado de guardado

  Scenario: [CON-07] Mostrar afinidad de una visita fuera del feed
    Given un egresado que visitó una convocatoria luego caducada
    When se envía GET /api/v1/convocatorias/historial/
    Then la respuesta tiene estado HTTP 200
    And la convocatoria caducada aparece una sola vez y conserva su afinidad
