# Auditoría de pantallas

Se comparan la vista de Django y la ruta independiente con los mismos datos sintéticos. El registro y su confirmación constituyen un flujo de alta. La confirmación se recorre en Selenium.

| Pantalla | Datos y comportamiento revisados | Contrato y resultado |
| --- | --- | --- |
| Portada | Métricas, categorías, empresa con logo, banda visible, antigüedad y cierre. | COR-01 incluye marca, bandas y fechas. La cuadrícula de destacadas ya respeta el límite del viewport móvil. |
| Acceso | Entradas por rol, sesión empresarial y retorno institucional. | AUTH-01/02 entregan la identidad. La recuperación usa allauth. El acceso demo de Django es local. |
| Registro empresarial | RUC, datos y archivos del formulario, confirmación y acceso de empresa pendiente. | EMP-01 y AUTH-01. El panel pendiente conserva el estado de verificación. |
| Alta de perfil | Consentimientos, padrón, datos verificados y declaración manual. | INT-01 y USR-03. La identidad verificada registra la fecha del cotejo. |
| Panel de egresado | Saludo, oportunidades, filtros, compatibilidad, salario y guardado. | USR-01 y MAT-01 recuperan nombre, logo y metadatos de cada oportunidad. CON-05 aplica el estado deseado. |
| Preferencias | Carrera, estado, frecuencias, preferencias y edición autorizada de logros. | USR-02–06 y TAX-01. Las restricciones de identidad y fuente se aplican en el servidor. |
| Configuración de credencial | Estado de publicación, enlace para compartir, credenciales visibles y revocación. | USR-02/07. El enlace apunta a la versión independiente. |
| Constancia pública | Identidad, QR, código, fecha de alta, validación y año de cada logro. | USR-08. El QR conserva verificación desde la URL compartida. El sello de identidad depende del padrón. |
| Detalle de convocatoria | Imagen de empresa, transparencia, salario autorizado, compatibilidad, cierre y salida de postulación. | CON-01, CON-04/05 y TAX-01. Los datos privados de contacto pertenecen a la edición. |
| Guardadas | Banda permitida, afinidad y motivos de oportunidades vigentes y caducadas. | CON-06 devuelve la evaluación directa. CON-05 conserva la posibilidad de retirar referencias propias. |
| Historial | Orden por visita, afinidad fuera del feed y guardados propios. | CON-07 evita reconsultar MAT-01 y el detalle. Abrir la ficha es una acción distinta que sí registra una vista. |
| Panel empresarial | Métricas, alcance, comentarios, aviso y transparencia por ítem. | EMP-04 entrega el desglose y la observación de la empresa. NOT-01 conserva el contador. |
| Perfil empresarial | Identidad visual, campos editables, completitud, cambio o retiro de imágenes y RUC de solo lectura. | EMP-02/03/04. El encabezado con RUC admite salto de fila en móvil. |
| Publicar | Campos por tipo, criterios de transparencia, puntaje en vivo y envío. | CON-09 actualiza el panel sin persistir. CON-02 valida y ejecuta el flujo de publicación. |
| Editar | Comentario, contacto y destino actuales, cálculo en vivo y corrección. | CON-08 recupera la ficha privada. CON-09 evalúa cambios. CON-03 aplica el reenvío. |
| Notificaciones | Campana, buzón, enlaces y marca de lectura. | NOT-01 consulta. NOT-02 marca de forma explícita. |
| Comunicados | Canal institucional, contador, enlaces y marcado. | NOT-01/02 conservan el ámbito del usuario. |
| Bandeja administrativa | Búsqueda, filtros, riesgo, alertas y lote elegible. | COR-02/05. La composición distingue pendientes, observadas y coincidencias. |
| Revisión administrativa | Datos legales, URLs, comparación real de duplicados y decisión. | COR-03/04. La transacción conserva observación y notificación juntas. |

Las diferencias visibles deliberadas son la URL del QR, la acción de marcado explícito de avisos y el acceso de demostración exclusivo del entorno Django. El detalle ofrece el destino de postulación mediante la acción autorizada. El uso local de Tailwind conserva el runtime que emplea la referencia visual.

[Capturas y medidas](comparacion-visual.md) · [Verificación funcional](validaciones.md)
