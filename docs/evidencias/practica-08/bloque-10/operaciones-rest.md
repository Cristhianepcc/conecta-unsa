# Inventario comprobado de operaciones REST

Los 33 identificadores, rutas, métodos, requisitos de seguridad y códigos HTTP de la base de Semana 3 se conservaron. Las dos nuevas operaciones pertenecen al editor empresarial.

| ID | Método | Ruta | Estado |
| --- | --- | --- | --- |
| AUTH-01 | POST | `/api/v1/auth/empresa/` | Conservada |
| AUTH-02 | POST | `/api/v1/auth/institucional/` | Conservada |
| AUTH-03 | POST | `/api/v1/auth/refresh/` | Conservada |
| AUTH-04 | POST | `/api/v1/auth/logout/` | Conservada |
| CON-01 | GET | `/api/v1/convocatorias/{id}/` | Conservada |
| CON-02 | POST | `/api/v1/convocatorias/` | Conservada |
| CON-03 | PATCH | `/api/v1/convocatorias/{id}/` | Conservada |
| CON-04 | POST | `/api/v1/convocatorias/{id}/postulacion/` | Conservada |
| CON-05 | PUT | `/api/v1/convocatorias/{id}/guardado/` | Conservada |
| CON-06 | GET | `/api/v1/convocatorias/guardadas/` | Conservada |
| CON-07 | GET | `/api/v1/convocatorias/historial/` | Conservada |
| CON-08 | GET | `/api/v1/convocatorias/{id}/edicion/` | Nueva |
| CON-09 | POST | `/api/v1/convocatorias/transparencia/` | Nueva |
| COR-01 | GET | `/api/v1/inicio/` | Conservada |
| COR-02 | GET | `/api/v1/admin/convocatorias/` | Conservada |
| COR-03 | GET | `/api/v1/admin/convocatorias/{id}/` | Conservada |
| COR-04 | POST | `/api/v1/admin/convocatorias/{id}/revision/` | Conservada |
| COR-05 | POST | `/api/v1/admin/convocatorias/aprobacion-lote/` | Conservada |
| EMP-01 | POST | `/api/v1/empresas/` | Conservada |
| EMP-02 | GET | `/api/v1/empresas/me/` | Conservada |
| EMP-03 | PATCH | `/api/v1/empresas/me/` | Conservada |
| EMP-04 | GET | `/api/v1/empresas/me/dashboard/` | Conservada |
| INT-01 | GET | `/api/v1/integraciones/validar-dni/` | Conservada |
| MAT-01 | GET | `/api/v1/matching/feed/` | Conservada |
| NOT-01 | GET | `/api/v1/notificaciones/` | Conservada |
| NOT-02 | PATCH | `/api/v1/notificaciones/lectura/` | Conservada |
| TAX-01 | GET | `/api/v1/taxonomia/` | Conservada |
| USR-01 | GET | `/api/v1/usuarios/me/` | Conservada |
| USR-02 | GET | `/api/v1/usuarios/me/perfil/` | Conservada |
| USR-03 | PUT | `/api/v1/usuarios/me/perfil/` | Conservada |
| USR-04 | PATCH | `/api/v1/usuarios/me/preferencias/` | Conservada |
| USR-05 | POST | `/api/v1/usuarios/me/credenciales/` | Conservada |
| USR-06 | DELETE | `/api/v1/usuarios/me/credenciales/{id}/` | Conservada |
| USR-07 | PUT | `/api/v1/usuarios/me/credencial-publica/` | Conservada |
| USR-08 | GET | `/api/v1/usuarios/credenciales-publicas/{slug}/` | Conservada |

[OpenAPI generado](../../../openapi.yaml) · [Contratos y tipos](../../../api/contratos-v1.md)
