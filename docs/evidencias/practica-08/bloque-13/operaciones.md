# Inventario final de REST v1

Las rutas de la tabla son relativas al prefijo **`/api/v1/`**. El acceso protegido usa JWT salvo el canje institucional por sesión Django y CSRF. Renovación y cierre reciben el refresh. Portada, registro empresarial y credencial pública activa son de acceso público.

#### Autenticación e identidad

| ID | Método | Ruta | Propósito |
| --- | --- | --- | --- |
| AUTH-01 | POST | `auth/empresa/` | Autenticar una empresa |
| AUTH-02 | POST | `auth/institucional/` | Canjear una sesión Google Workspace verificada |
| AUTH-03 | POST | `auth/refresh/` | Rotar el refresh token |
| AUTH-04 | POST | `auth/logout/` | Revocar el refresh token |
| AUTH-05 | POST | `auth/demo/` | Autenticar una cuenta sintética en desarrollo |
| USR-01 | GET | `usuarios/me/` | Leer la identidad autenticada |
| USR-02 | GET | `usuarios/me/perfil/` | Leer el perfil de talento |
| USR-03 | PUT | `usuarios/me/perfil/` | Completar el perfil y otorgar consentimiento |
| USR-04 | PATCH | `usuarios/me/preferencias/` | Editar preferencias propias |
| USR-05 | POST | `usuarios/me/credenciales/` | Agregar una credencial autodeclarada |
| USR-06 | DELETE | `usuarios/me/credenciales/{id}/` | Eliminar una credencial autodeclarada propia |
| USR-07 | PUT | `usuarios/me/credencial-publica/` | Activar o revocar la credencial pública |
| USR-08 | GET | `usuarios/credenciales-publicas/{slug}/` | Leer una credencial pública activa |

#### Empresas y convocatorias

| ID | Método | Ruta | Propósito |
| --- | --- | --- | --- |
| EMP-01 | POST | `empresas/` | Registrar empresa y cuenta de reclutador |
| EMP-02 | GET | `empresas/me/` | Leer la empresa vinculada |
| EMP-03 | PATCH | `empresas/me/` | Editar la empresa vinculada y sus imágenes |
| EMP-04 | GET | `empresas/me/dashboard/` | Consultar métricas de la empresa |
| CON-01 | GET | `convocatorias/{id}/` | Leer una convocatoria visible |
| CON-02 | POST | `convocatorias/` | Enviar una convocatoria válida |
| CON-03 | PATCH | `convocatorias/{id}/` | Corregir y reenviar una convocatoria propia |
| CON-04 | POST | `convocatorias/{id}/postulacion/` | Obtener el medio de postulación externo |
| CON-05 | PUT | `convocatorias/{id}/guardado/` | Fijar el estado de guardado |
| CON-06 | GET | `convocatorias/guardadas/` | Listar convocatorias guardadas |
| CON-07 | GET | `convocatorias/historial/` | Listar convocatorias visitadas |
| CON-08 | GET | `convocatorias/{id}/edicion/` | Leer la convocatoria propia para edición |
| CON-09 | POST | `convocatorias/transparencia/` | Evaluar transparencia sin guardar el borrador |

#### Consultas, avisos y moderación

| ID | Método | Ruta | Propósito |
| --- | --- | --- | --- |
| MAT-01 | GET | `matching/feed/` | Consultar recomendaciones de Matching |
| NOT-01 | GET | `notificaciones/` | Consultar el buzón sin cambiar su lectura |
| NOT-02 | PATCH | `notificaciones/lectura/` | Marcar avisos propios como leídos |
| TAX-01 | GET | `taxonomia/` | Consultar el catálogo académico activo |
| INT-01 | GET | `integraciones/validar-dni/` | Validar un DNI contra el padrón |
| COR-01 | GET | `inicio/` | Obtener datos de portada |
| COR-02 | GET | `admin/convocatorias/` | Listar convocatorias en revisión |
| COR-03 | GET | `admin/convocatorias/{id}/` | Abrir el detalle de moderación |
| COR-04 | POST | `admin/convocatorias/{id}/revision/` | Aplicar una decisión de moderación |
| COR-05 | POST | `admin/convocatorias/aprobacion-lote/` | Aprobar pendientes limpias en lote |

[Contratos y validaciones de las operaciones](../../../api/contratos-v1.md) · [OpenAPI](../../../openapi.yaml)
