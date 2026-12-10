# Guion de presentación final

| Minutos | Mostrar | Explicar |
| --- | --- | --- |
| 0–2 | Diagnóstico y diagrama anterior de dependencias | Dos ciclos, accesos a datos ajenos e importaciones desde vistas. La modularización lógica asignó responsabilidades antes de mover código. [Diagnóstico](../../../architecture/diagnostico.md) · [Diagrama anterior](../diagramas/dependencias-antes.svg) |
| 2–4 | Context Map y ejemplo de una observación | Siete contextos y un adaptador de padrón. C13 resuelve la decisión en Convocatorias y C15 crea el aviso en la misma transacción cuando corresponde. [Context Map](../../../architecture/context-map.md) · [C01–C16](../../../architecture/contratos-internos.md) |
| 4–6 | Un escenario Gherkin y su request en Postman | Los 70 escenarios describen el estado inicial, la operación y la respuesta esperada. Los ocho módulos de Postman ejecutan esos contratos. [Gherkin](../../../bdd/) · [Resultados Newman](newman.json) |
| 6–8 | Swagger UI, operación AUTH-02 y esquema de error | El contrato contiene 33 operaciones. Google/allauth establece la identidad institucional, Django exige CSRF para el canje y las API verifican el rol. El refresh válido rota. [OpenAPI](../../../openapi.yaml) · [JWT](diagramas.md#autenticación-y-renovación) |
| 8–11 | Portada, login de empresa, dashboard y edición | Abrir `/app/` y el panel Network de Chrome. Mostrar un GET de portada, el POST de login y una operación de convocatorias. Ocultar credenciales, JWT y respuestas de autenticación. [Demostración](demo-reproducible-final.md) · [Trazas saneadas](http-frontend.json) |
| 11–13 | Recorrido del egresado y observación administrativa | Mostrar las capturas o repetir las pruebas funcionales. La decisión de moderación permanece en el backend y el frontend obtiene el aviso por REST. [Resultados](informe-final.md) |
| 13–15 | PostgreSQL, cobertura y pendientes | Exponer las diferencias con semana 2, la validación disponible y las comprobaciones que requieren intervención del equipo. [Informe final](informe-final.md) |
