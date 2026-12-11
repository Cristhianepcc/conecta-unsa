# Práctica 08 · Issue #35 · Responsable asignado: JPostigo48
@implementado @empresas
Feature: Perfil y panel de la empresa
  Módulo Empresas. Contrato REST v1 implementado.

  Scenario: [EMP-02] Consultar la empresa vinculada
    Given un reclutador autenticado con una empresa activa vinculada
    When se envía GET /api/v1/empresas/me/
    Then la respuesta tiene estado HTTP 200
    And se devuelve el ID de su empresa, su estado activo y su verificación

  Scenario: [EMP-02] Denegar el perfil de empresa a un egresado
    Given un egresado autenticado
    When se envía GET /api/v1/empresas/me/
    Then la respuesta tiene estado HTTP 403
    And el error indica que el rol carece de permiso

  Scenario: [EMP-03] Actualizar la descripción de la empresa
    Given un reclutador autenticado con una empresa vinculada
    When se envía PATCH /api/v1/empresas/me/ con el siguiente JSON
      """
      {"descripcion":"Descripción sintética actualizada"}
      """
    Then la respuesta tiene estado HTTP 200
    And se devuelve la nueva descripción y el ID de su empresa

  Scenario: [EMP-03] Impedir cambios del RUC
    Given un reclutador autenticado que intenta editar el RUC de su empresa
    When se envía PATCH /api/v1/empresas/me/ con el siguiente JSON
      """
      {"ruc":"00000000009"}
      """
    Then la respuesta tiene estado HTTP 400
    And la validación identifica el campo de solo lectura ruc

  Scenario: [EMP-04] Consultar el panel de una empresa activa
    Given un reclutador de una empresa activa con al menos una convocatoria en su panel
    When se envía GET /api/v1/empresas/me/dashboard/
    Then la respuesta tiene estado HTTP 200
    And el panel contiene métricas y solo convocatorias propias
    And cada convocatoria propia incluye comentario de revisión y criterios de transparencia

  Scenario: [EMP-04] Limitar el panel de una empresa pendiente
    Given un reclutador autenticado cuya empresa está pendiente de verificación
    When se envía GET /api/v1/empresas/me/dashboard/
    Then la respuesta tiene estado HTTP 200
    And el panel muestra el estado pendiente y omite métricas y convocatorias operativas
