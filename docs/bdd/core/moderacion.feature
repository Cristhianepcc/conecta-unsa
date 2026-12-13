# Práctica 08 · Issue #35 · Responsable asignado: JPostigo48
@implementado @core
Feature: Moderación de convocatorias
  Módulo Core y administración. Contrato REST v1 implementado.

  Scenario: [COR-02] Listar pendientes de revisión
    Given un administrador vigente en la allowlist y una convocatoria pendiente con un título conocido
    When se envía GET /api/v1/admin/convocatorias/?filtro=pendiente&q={{conv_pendiente_busqueda}}
    Then la respuesta tiene estado HTTP 200
    And la bandeja filtrada contiene la convocatoria pendiente y las métricas de moderación

  Scenario: [COR-02] Denegar la bandeja a un reclutador
    Given un reclutador autenticado
    When se envía GET /api/v1/admin/convocatorias/
    Then la respuesta tiene estado HTTP 403
    And el error indica que el rol carece de permiso

  Scenario: [COR-03] Abrir el detalle de moderación
    Given un administrador y una convocatoria pendiente
    When se envía GET /api/v1/admin/convocatorias/{{conv_pendiente_id}}/
    Then la respuesta tiene estado HTTP 200
    And se devuelve la convocatoria seleccionada con alertas, duplicados y faltantes
    And el administrador recibe el RUC y la razón social legal

  Scenario: [COR-04] Observar con un comentario
    Given un administrador y una convocatoria pendiente con reclutador vinculado
    When se envía POST /api/v1/admin/convocatorias/{{conv_observar_id}}/revision/ con el siguiente JSON
      """
      {"accion":"observar","comentario":"Completar requisitos de la convocatoria"}
      """
    Then la respuesta tiene estado HTTP 200
    And la convocatoria pasa a observada y se devuelve el comentario registrado

  Scenario: [COR-04] Exigir comentario al observar
    Given un administrador y una convocatoria pendiente
    When se envía POST /api/v1/admin/convocatorias/{{conv_pendiente_id}}/revision/ con el siguiente JSON
      """
      {"accion":"observar","comentario":" "}
      """
    Then la respuesta tiene estado HTTP 400
    And la validación identifica el comentario obligatorio

  Scenario: [COR-04] Rechazar una transición desde un estado terminal
    Given un administrador y una convocatoria caducada
    When se envía POST /api/v1/admin/convocatorias/{{conv_caducada_id}}/revision/ con el siguiente JSON
      """
      {"accion":"aprobar"}
      """
    Then la respuesta tiene estado HTTP 409
    And el error indica que la transición no está permitida

  Scenario: [COR-05] Aprobar en lote solo las pendientes sin alertas
    Given un administrador, una convocatoria pendiente limpia y una pendiente con alertas
    When se envía POST /api/v1/admin/convocatorias/aprobacion-lote/ con el siguiente JSON
      """
      {"ids":[{{conv_lote_limpia_id}},{{conv_lote_alerta_id}}]}
      """
    Then la respuesta tiene estado HTTP 200
    And el lote aprueba solo la limpia e informa la otra como omitida por alertas
