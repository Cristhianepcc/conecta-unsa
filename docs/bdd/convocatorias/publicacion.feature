# Práctica 08 · Issue #35 · Responsable asignado: JPostigo48
@implementado @convocatorias
Feature: Envío y corrección de convocatorias
  Módulo Convocatorias. Contrato REST v1 implementado.

  Scenario: [CON-02] Enviar una convocatoria a revisión
    Given una empresa activa y un empleo válido cuya transparencia queda por debajo del umbral de publicación automática
    When se envía POST /api/v1/convocatorias/ con el siguiente JSON
      """
      {"tipo":"empleo","titulo":"Puesto de prueba BDD","descripcion":"Convocatoria sintética para el equipo de pruebas. Describe las funciones, requisitos de ejemplo y proceso de postulación.","modalidad":"hibrido","ubicacion":"Arequipa","duracion_estimada":"6 meses","fecha_limite":"{{fecha_limite}}","medio_postulacion":"https://example.invalid/postular","email_contacto":"empleos@example.invalid","no_discriminacion":true,"regimen":"Régimen de prueba","carreras_objetivo":[{{carrera_activa_id}}]}
      """
    Then la respuesta tiene estado HTTP 201
    And la convocatoria queda pendiente y vinculada a la empresa del reclutador

  Scenario: [CON-02] Publicar por semáforo de confianza
    Given una empresa activa verificada, sin alertas ni publicaciones similares y con los pesos predeterminados
    When se envía POST /api/v1/convocatorias/ con el siguiente JSON
      """
      {"tipo":"empleo","titulo":"Convocatoria de publicación automática BDD","descripcion":"Convocatoria sintética para el equipo de pruebas. Describe las funciones, requisitos de ejemplo y proceso de postulación.","modalidad":"hibrido","ubicacion":"Arequipa","duracion_estimada":"6 meses","fecha_limite":"{{fecha_limite}}","medio_postulacion":"https://example.invalid/postular","email_contacto":"empleos@example.invalid","no_discriminacion":true,"regimen":"Régimen de prueba","carreras_objetivo":[{{carrera_activa_id}}],"banda_salarial_min":"1900.00","banda_salarial_max":"2400.00","vacantes":2,"beneficios":"Beneficios de prueba","discapacidad":true}
      """
    Then la respuesta tiene estado HTTP 201
    And la convocatoria queda publicada automáticamente y tiene una fecha de publicación

  Scenario: [CON-02] Rechazar remuneración en voluntariado
    Given un reclutador de una empresa activa que ofrece un monto positivo para voluntariado
    When se envía POST /api/v1/convocatorias/ con el siguiente JSON
      """
      {"tipo":"voluntariado","titulo":"Puesto de prueba BDD","descripcion":"Convocatoria sintética para el equipo de pruebas. Describe las funciones, requisitos de ejemplo y proceso de postulación.","modalidad":"hibrido","ubicacion":"Arequipa","duracion_estimada":"6 meses","fecha_limite":"{{fecha_limite}}","medio_postulacion":"https://example.invalid/postular","email_contacto":"empleos@example.invalid","no_discriminacion":true,"regimen":"Régimen de prueba","carreras_objetivo":[{{carrera_activa_id}}],"subvencion_remuneracion":"400.00"}
      """
    Then la respuesta tiene estado HTTP 400
    And la validación identifica subvencion_remuneracion

  Scenario: [CON-02] Impedir publicación por una empresa pendiente
    Given un reclutador autenticado cuya empresa está pendiente
    When se envía POST /api/v1/convocatorias/ con el siguiente JSON
      """
      {"tipo":"empleo","titulo":"Puesto de prueba BDD","descripcion":"Convocatoria sintética para el equipo de pruebas. Describe las funciones, requisitos de ejemplo y proceso de postulación.","modalidad":"hibrido","ubicacion":"Arequipa","duracion_estimada":"6 meses","fecha_limite":"{{fecha_limite}}","medio_postulacion":"https://example.invalid/postular","email_contacto":"empleos@example.invalid","no_discriminacion":true,"regimen":"Régimen de prueba","carreras_objetivo":[{{carrera_activa_id}}]}
      """
    Then la respuesta tiene estado HTTP 403
    And el error indica que la empresa no puede publicar

  Scenario: [CON-03] Corregir y reenviar una convocatoria observada
    Given un reclutador de empresa activa con una convocatoria propia observada, válida al corregirla y con transparencia inferior a 80
    When se envía PATCH /api/v1/convocatorias/{{conv_observada_id}}/ con el siguiente JSON
      """
      {"titulo":"Título BDD corregido"}
      """
    Then la respuesta tiene estado HTTP 200
    And se devuelve el título corregido y la convocatoria vuelve a pendiente

  Scenario: [CON-03] Ocultar una convocatoria de otra empresa al editar
    Given un reclutador autenticado y una convocatoria perteneciente a otra empresa
    When se envía PATCH /api/v1/convocatorias/{{conv_ajena_id}}/ con el siguiente JSON
      """
      {"titulo":"Cambio BDD"}
      """
    Then la respuesta tiene estado HTTP 404
    And el error informa que la convocatoria no se encontró

  Scenario: [CON-08] Leer los datos de la convocatoria propia para editar
    Given un reclutador con una convocatoria propia observada
    When se envía GET /api/v1/convocatorias/{{conv_observada_id}}/edicion/
    Then la respuesta tiene estado HTTP 200
    And el editor recibe el correo de contacto y el destino de postulación de la empresa

  Scenario: [CON-08] Proteger la lectura del editor de otra empresa
    Given un reclutador autenticado y una convocatoria de otra empresa
    When se envía GET /api/v1/convocatorias/{{conv_ajena_id}}/edicion/
    Then la respuesta tiene estado HTTP 404
    And el recurso es indistinguible de un ID inexistente

  Scenario: [CON-08] Restringir el editor al rol empresarial
    Given un egresado autenticado
    When se envía GET /api/v1/convocatorias/{{conv_observada_id}}/edicion/
    Then la respuesta tiene estado HTTP 403
    And el error indica permiso insuficiente

  Scenario: [CON-09] Evaluar la transparencia de un borrador sin publicar
    Given un reclutador de empresa activa y un borrador parcial con vacantes
    When se envía POST /api/v1/convocatorias/transparencia/ con el siguiente JSON
      """
      {"vacantes":3}
      """
    Then la respuesta tiene estado HTTP 200
    And el servidor puntúa las vacantes y marca los campos fundamentales ausentes

  Scenario: [CON-09] Impedir evaluar un borrador de otra empresa
    Given un reclutador de empresa activa y un ID de otra empresa
    When se envía POST /api/v1/convocatorias/transparencia/ con el siguiente JSON
      """
      {"convocatoria_id":{{conv_ajena_id}}}
      """
    Then la respuesta tiene estado HTTP 404
    And el servidor protege la ficha ajena

  Scenario: [CON-09] Impedir la evaluación a una empresa pendiente
    Given un reclutador vinculado a una empresa pendiente de activación
    When se envía POST /api/v1/convocatorias/transparencia/ con el siguiente JSON
      """
      {}
      """
    Then la respuesta tiene estado HTTP 403
    And el servidor indica permiso insuficiente
