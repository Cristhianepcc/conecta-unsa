# Arquitectura — CONECTA UNSA

> Registro de decisión arquitectónica (ADR). Incluye la arquitectura elegida, las alternativas
> evaluadas y el camino evolutivo. Amarra a los principios de `propuesta.md` y `stack-conecta-unsa.md`:
> software público, equipo pequeño, sin IA, auditable, replicable, sin proveedores externos.

## Estado y diseño de la Práctica 08

CONECTA UNSA opera con un backend monolítico modular Django y PostgreSQL. La
aplicación estática de `frontend/` se sirve en `/` y consume las 36 operaciones
REST versionadas. Django conserva allauth, el puente de sesión, la recuperación de contraseña y Django Admin.
Las vistas HTML de negocio se retiraron después de verificar la paridad. El [diagnóstico del Bloque 2](docs/architecture/diagnostico.md)
registra el estado anterior a la modularización.

Los bloques 3 a 5 implementan las fronteras de los [siete contextos y la capa de padrón](docs/architecture/context-map.md)
mediante los [contratos C01–C16](docs/architecture/contratos-internos.md).
La [implementación de la Práctica 08](docs/architecture/implementacion-bloques-3-a-5.md)
registra los cambios, las excepciones de composición y las comprobaciones. El
[plan de migración](docs/architecture/plan-migracion.md) y la
[matriz de trazabilidad](docs/architecture/trazabilidad.md) conservan la referencia de diseño.
Las decisiones provisionales del issue #33 siguen pendientes de ratificación.

Los [contratos REST](docs/api/contratos-v1.md) y [OpenAPI](docs/openapi.yaml)
describen las 33 operaciones implementadas. El [frontend](frontend/README.md) se
puede servir junto a Django o desde un origen autorizado. La API de DNI anterior
conserva su autenticación por sesión Django.

---

## 0. ¿Qué "escalabilidad" importa aquí?

Una bolsa de trabajo universitaria **no** necesita aguantar millones de usuarios concurrentes
(escala universitaria = decenas de miles, tráfico modesto). La escalabilidad que importa es:

| Eje | ¿Relevante? |
|---|---|
| **De alcance/configuración** (más carreras, reglas, posgrado) | 🔴 Crítico |
| **De replicación** (otras universidades lo adoptan) | 🔴 Crítico |
| **Organizacional** (equipo pequeño lo mantiene) | 🔴 Crítico |
| De tráfico (millones de requests) | 🟢 Secundario |

Elegir optimizando el eje equivocado (tráfico) pierde en los ejes que sí importan.

---

## 1. Decisión vigente: backend modular y frontend estático

El backend conserva el despliegue monolítico, las fronteras por contexto y la base PostgreSQL.
El frontend se compone de HTML, CSS y módulos JavaScript que se pueden servir de forma
independiente. Django REST Framework adapta HTTP a los casos de uso y contratos internos.
La autenticación REST usa Simple JWT. Google/allauth conserva la autenticación institucional
con un canje protegido por CSRF. Django Admin conserva la operación administrativa fuera de REST.

La decisión inicial fue usar plantillas SSR como presentación principal. Los flujos HTML
siguen disponibles durante la transición. El módulo de presentación estático comparte
el diseño institucional y usa REST para la lectura y escritura de sus datos.

---

## 2. Alternativas evaluadas al inicio del proyecto

| Arquitectura | Software público / control | Mantenible (equipo chico) | Django Admin gratis | Escala alcance/config | Replicable | Build MVP |
|---|:--:|:--:|:--:|:--:|:--:|:--:|
| **1. Monolito modular Django (SSR)** | ✅ | ✅ | ✅ | ✅✅ | ✅ | ✅ |
| 2. Django API (DRF) + SPA React | ✅ | ⚠️ 2 stacks | ✅ | ✅ | ⚠️ | ⚠️ lento |
| 3. Next.js full-stack | ⚠️ Node | ⚠️ | ❌ lo construyes | ✅ | ⚠️ | ✅ |
| 4. Supabase/Firebase (BaaS) | ❌ datos fuera | ✅ | ❌ | ✅ tráfico | ❌ lock-in | ✅ |
| 5. Microservicios | ✅ | ❌❌ | ❌ | ⚠️ tráfico | ❌ complejo | ❌ |

**Por qué cae cada una:**
- **2 (API + SPA):** al inicio, React habría añadido un segundo stack y una etapa de
  compilación de Node. La semana 3 incorporó la API y eligió una aplicación estática
  con HTML, CSS y JavaScript modular.
- **3 (Next.js):** lo descarta `stack-conecta-unsa.md`; **pierdes Django Admin** (construirías todo
  el CRUD); Python es más accesible para mantenimiento en contexto académico peruano.
- **4 (BaaS):** descartado por el stack doc; **datos sensibles del estudiante (Ley 29733) saldrían
  del control institucional** → una universidad pública necesita soberanía de datos; lock-in mata replicación.
- **5 (Microservicios):** la propuesta dice "monolito, sin microservicios"; complejidad operativa
  sin beneficio a escala universitaria.

La decisión inicial adoptó la opción 1. La semana 3 mantuvo su backend modular y
separó las pantallas de negocio con una aplicación estática. La configuración como
datos sigue siendo el mecanismo para ampliar el alcance (§5).

---

## 3. Organización implementada

```
Frontend estático bajo /app/               ← Presentación desacoplada
DRF y JWT bajo /api/v1/                    ← Adaptadores REST y autenticación
Vistas, templates y admin Django           ← Transición HTML y operación administrativa
Composición Django                        ← Portada, detalle, moderación y dashboards
Operaciones públicas Python                ← Contratos C01–C16, IDs y proyecciones
Políticas de negocio                       ← Matching, publicación, transparencia y moderación
Modelos Django y adaptadores               ← Datos propios, consultas y entrega de correo
PostgreSQL (+ pg_trgm)                      ← Persistencia e integridad referencial
```

---

## 4. Apps registradas

| App | Responsabilidad |
|---|---|
| `taxonomia` | Área · Facultad · Carrera · GrupoAfin |
| `usuarios` | Usuario+rol · Egresado (estado, credenciales) · preferencias |
| `empresas` | Empresa (RUC, referencial) · Reclutador · estados |
| `convocatorias` | Convocatoria (8 tipos) · estados · alertas · transparencia · carreras objetivo |
| `matching` | Motor (servicios): elegibilidad · filtro por carrera · ranking explicable |
| `notificaciones` | Resumen semanal (cron) · Resend · campana in-app |
| `core` | Configuración-como-datos (incluida AdminAllowlist) · portada · panel de moderación |
| `integraciones` | Adaptador de padrón académico · validación de DNI |

Las dependencias entre contextos pasan por las operaciones de aplicación y el
vocabulario compartido del Context Map. Las relaciones entre contextos de negocio
usan IDs, con claves foráneas físicas en PostgreSQL. La composición web y los
adaptadores de autenticación se comprueban aparte del grafo de negocio.

---

## 5. Decisión central: "Configuración-como-datos"

Todo lo que podría cambiar vive en **tablas editables por el admin**, no hardcodeado:
taxonomía/GrupoAfin · matriz de elegibilidad (estado×tipo) · pesos de transparencia ·
parámetros legales (RMV, jornadas) · allowlist de admins.

**Por qué es la decisión más importante:**
- **Auditable** → cada regla es un dato visible (la propuesta exige "reglas transparentes y auditables").
- **Escalable sin programar** → posgrado = una fila; cambiar RMV = editar un valor. Es el argumento
  de Escalabilidad (20% de la rúbrica): *"crece con configuración, no con código"*.
- **Mantenible** → el admin ajusta reglas sin un programador.

---

## 6. Capa de servicios (lógica fuera de vistas/modelos)

Matching aplica elegibilidad, compatibilidad y ranking sobre proyecciones de
Configuración, Talento y Convocatorias. La recomendación conserva el puntaje,
los motivos y los chips de afinidad. Convocatorias aplica las políticas de publicación,
transparencia y moderación, y su infraestructura consulta duplicados con PostgreSQL.
Las pruebas cubren tanto las políticas aisladas como sus contratos y rutas Django.

---

## 7. Otras decisiones

| Tema | Decisión | Por qué |
|---|---|---|
| Auth | `django-allauth` (Google), Django auth (empresa), Simple JWT para v1 | Canje institucional con CSRF, rotación de refresh y control de roles en el servidor |
| Admin | Django Admin para gestión de datos y panel estático de moderación | Operación interna y revisión de convocatorias mediante COR-02–05 |
| Notificaciones | Comando `manage.py` + cron Railway + Resend | "Sin Celery/Redis" (propuesta); simple |
| Config | 12-factor, env vars, settings por entorno | Deploy reproducible, secretos fuera del repo |
| Runtime | Python 3.13 · Gunicorn · WhiteNoise · `dj-database-url` | Estable, estándar Railway |

---

## 8. Camino evolutivo (no nos encierra)

```
HOY:  Monolito modular (un deploy, simple)
  ├─ ¿app móvil?       → consume la interfaz REST versionada de Django
  ├─ ¿módulo crece?    → primero validas sus contratos y límites internos
  └─ ¿más tráfico?     → más workers Gunicorn + caché + réplica de lectura Postgres
```

Patrón **"monolito primero, extraes después"** (Fowler): empiezas simple y la estructura modular
deja crecer sin reescribir. Las otras opciones cobran la complejidad **hoy** por una escala que
quizás nunca llegue.

---

## Conclusión

Un sistema **simple de operar** (monolito, sin piezas exóticas) pero **inteligente por configuración**
(reglas como datos auditables) — exactamente lo que necesita una universidad pública: poco
mantenimiento, máximo control, replicable.
