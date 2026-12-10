# Arquitectura y autenticación

## Frontend y backend

```mermaid
flowchart LR
    Navegador["Frontend estático en el navegador"]
    Inicio["Shell, módulos CSS y JS y PWA"]
    REST["Django REST Framework /api/v1/"]
    Docs["OpenAPI y Swagger UI"]
    HTML["Vistas HTML de transición y Django Admin"]
    C["Composición y contratos C01–C16"]
    Dom["Siete contextos de negocio"]
    Padron["Adaptador anticorrupción del padrón"]
    DB[("PostgreSQL 16")]
    Inicio --> Navegador
    Navegador -->|"HTTPS y JSON o multipart"| REST
    REST --> C
    HTML --> C
    C --> Dom
    C --> Padron
    Dom --> DB
    Docs -.-> REST
```

El montaje de mismo origen sirve el shell en `/app/`. El frontend estático puede ejecutarse en un origen permitido mediante CORS y la URL base configurable. Los recursos de la PWA se limitan al shell público.

## Autenticación y renovación

```mermaid
sequenceDiagram
    participant B as Navegador
    participant A as Django y allauth
    participant G as Google Workspace
    participant J as REST y Simple JWT
    participant P as PostgreSQL
    alt Cuenta de empresa
        B->>J: AUTH-01 con credenciales de la cuenta
        J->>P: Validar cuenta y vínculo de reclutador
    else Sesión institucional
        B->>A: Iniciar acceso institucional
        A->>G: OAuth
        G-->>A: Identidad verificada por el proveedor
        B->>A: Pedir token CSRF del puente
        B->>J: AUTH-02 con sesión y CSRF
        J->>P: Confirmar identidad y allowlist vigente
    end
    J-->>B: Access de 5 min y refresh de 7 días
    B->>J: Petición con Bearer
    J->>P: Verificar cuenta y rol
    B->>J: AUTH-03 al vencer access
    J->>P: Bloquear fila y revocar refresh anterior
    J-->>B: Nuevo par de tokens
    B->>J: AUTH-04 al cerrar sesión
    J->>P: Revocar refresh
    B->>A: Cerrar sesión Django con CSRF
```

El cliente conserva los tokens en memoria y comparte una sola renovación entre peticiones concurrentes. La cuenta, sus permisos y la vigencia de la allowlist se comprueban en backend. Consulta los detalles de claves, duración y revocación en la [documentación de autenticación](../../../api/autenticacion-v1.md).
