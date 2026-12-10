# Trazabilidad de operaciones REST

Cada identificador coincide en los contratos, OpenAPI, los escenarios Gherkin y los resultados de Newman. Los números corresponden a la ejecución final contra PostgreSQL.

| ID | Método | Ruta | Escenarios aprobados |
| --- | --- | --- | ---: |
| AUTH-01 | POST | `/api/v1/auth/empresa/` | 2 |
| AUTH-02 | POST | `/api/v1/auth/institucional/` | 3 |
| AUTH-03 | POST | `/api/v1/auth/refresh/` | 2 |
| AUTH-04 | POST | `/api/v1/auth/logout/` | 1 |
| USR-01 | GET | `/api/v1/usuarios/me/` | 2 |
| USR-02 | GET | `/api/v1/usuarios/me/perfil/` | 1 |
| USR-03 | PUT | `/api/v1/usuarios/me/perfil/` | 2 |
| USR-04 | PATCH | `/api/v1/usuarios/me/preferencias/` | 2 |
| USR-05 | POST | `/api/v1/usuarios/me/credenciales/` | 1 |
| USR-06 | DELETE | `/api/v1/usuarios/me/credenciales/{id}/` | 3 |
| USR-07 | PUT | `/api/v1/usuarios/me/credencial-publica/` | 2 |
| USR-08 | GET | `/api/v1/usuarios/credenciales-publicas/{slug}/` | 2 |
| EMP-01 | POST | `/api/v1/empresas/` | 2 |
| EMP-02 | GET | `/api/v1/empresas/me/` | 2 |
| EMP-03 | PATCH | `/api/v1/empresas/me/` | 2 |
| EMP-04 | GET | `/api/v1/empresas/me/dashboard/` | 2 |
| CON-01 | GET | `/api/v1/convocatorias/{id}/` | 2 |
| CON-02 | POST | `/api/v1/convocatorias/` | 4 |
| CON-03 | PATCH | `/api/v1/convocatorias/{id}/` | 2 |
| CON-04 | POST | `/api/v1/convocatorias/{id}/postulacion/` | 2 |
| CON-05 | PUT | `/api/v1/convocatorias/{id}/guardado/` | 1 |
| CON-06 | GET | `/api/v1/convocatorias/guardadas/` | 1 |
| CON-07 | GET | `/api/v1/convocatorias/historial/` | 1 |
| MAT-01 | GET | `/api/v1/matching/feed/` | 4 |
| NOT-01 | GET | `/api/v1/notificaciones/` | 2 |
| NOT-02 | PATCH | `/api/v1/notificaciones/lectura/` | 2 |
| TAX-01 | GET | `/api/v1/taxonomia/` | 2 |
| COR-01 | GET | `/api/v1/inicio/` | 1 |
| COR-02 | GET | `/api/v1/admin/convocatorias/` | 2 |
| COR-03 | GET | `/api/v1/admin/convocatorias/{id}/` | 1 |
| COR-04 | POST | `/api/v1/admin/convocatorias/{id}/revision/` | 3 |
| COR-05 | POST | `/api/v1/admin/convocatorias/aprobacion-lote/` | 1 |
| INT-01 | GET | `/api/v1/integraciones/validar-dni/` | 3 |
| INT-LEG | GET y HEAD | `/api/validar-dni/` | 5 |
| **Total** | | **33 v1 y una ruta de compatibilidad** | **70** |

HEAD figura como prueba de método no permitido de la ruta anterior.

[Contratos](../../../api/contratos-v1.md) · [OpenAPI](../../../openapi.yaml) · [Gherkin](../../../bdd/) · [Reporte individual](newman.json)
