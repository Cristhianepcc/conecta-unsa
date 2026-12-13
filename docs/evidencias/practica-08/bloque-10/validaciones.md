# Validaciones del Bloque 10

Entorno de verificación con PostgreSQL 16.16, Python 3.13, Django 6.0.6, Newman y Chrome en modo sin interfaz. Las ejecuciones usan cuentas y datos sintéticos. El canje institucional se verificó con una sesión de prueba emitida por allauth.

| Verificación | Resultado |
| --- | --- |
| Suite integral | 238 pruebas y 43 subpruebas aprobadas. Incluye regresión Django, casos de negocio, REST, seguridad, OpenAPI, arquitectura, Newman y Selenium. [Resumen](reportes/pytest.json) |
| Arquitectura | Pruebas de dependencias y contratos públicos aprobadas. La evaluación de afinidad pertenece a Matching y la de transparencia a Convocatorias. La API adapta las proyecciones y la composición existente. |
| OpenAPI | Regenerado con `manage.py spectacular --file docs/openapi.yaml --validate --fail-on-warn`. Coincide con el esquema emitido por Django, los contratos publicados y los casos Postman. Las 33 rutas, métodos, requisitos de seguridad y códigos HTTP previos se conservan. [Inventario](operaciones-rest.md) |
| BDD y Postman | Parser Gherkin y JSON Schema v2.1 aprobados. Ocho colecciones, 13 features, 78 escenarios y 156 scripts válidos. Newman ejecutó las 78 solicitudes con 156 aserciones aprobadas, incluidos los cinco escenarios de compatibilidad. [Resultados](newman.json) |
| Permisos y efectos | Verificados el editor propio frente al ajeno, roles incorrectos, empresa pendiente, estados terminales y credenciales revocadas. Las pruebas comparan las filas de interacción antes y después de consultar afinidad. Evalúan un borrador y comprueban que convocatorias, historial y notificaciones siguen intactos. |
| Navegador | Recorridos de egresado, reclutador y administración, registro, menú móvil, cierre y renovación. El servidor estático de otro puerto completa el canje institucional, el editor privado con evaluación dinámica y la consulta de moderación. [Recorridos](reportes/recorridos/) |
| Comparación | 38 pares con dimensiones iguales y datos equivalentes en las pantallas auditadas. La comprobación del ancho pasó en portada y perfil de empresa para las dos variantes. [Capturas y medidas](comparacion-visual.md) |
| Comprobaciones locales | `manage.py check`, detección de migraciones y sintaxis JavaScript aprobados. |

El servidor de pruebas emitió avisos sobre el directorio de estáticos de despliegue y el cliente Selenium emitió un aviso de obsolescencia. Las capturas se sirvieron desde los recursos estáticos del proyecto. Queda disponible la comprobación manual del proveedor OAuth configurado en el entorno institucional.
