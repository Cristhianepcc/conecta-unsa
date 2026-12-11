# CONECTA UNSA

## Inicio rápido

En Linux, usa Git, Bash, GNU Make y Docker Engine con el complemento Docker Compose. En Windows, usa PowerShell, Git for Windows y Docker Desktop iniciado en modo de contenedores Linux. Compose debe admitir `up --wait`. [Instalación oficial de Docker Compose](https://docs.docker.com/compose/install/)

Clona el repositorio y ejecuta desde su raíz el comando de tu plataforma.

```bash
make dev
```

```powershell
.\dev.ps1
```

El comando crea la configuración local al primer uso, prepara la imagen, espera a PostgreSQL 16, aplica las migraciones, completa los datos base y arranca Django con recarga automática. Docker incluye Python 3.13, Chromium y Newman.

| Acceso | URL predeterminada |
| --- | --- |
| Interfaz Django | <http://127.0.0.1:8000/> |
| Frontend REST | <http://127.0.0.1:8000/app/> |
| OpenAPI y Swagger | <http://127.0.0.1:8000/api/v1/openapi/> · <http://127.0.0.1:8000/api/v1/swagger/> |

### Comandos del entorno

Usa `make <comando>` en Linux o `.dev.ps1 <comando>` en Windows. Por ejemplo, `make seed` y `.dev.ps1 seed` cargan la demostración.

| Comando | Qué hace |
| --- | --- |
| `help` | Muestra todos los comandos y alias. |
| `setup` / `build` | Prepara la configuración e imagen local, o construye la imagen explícitamente. |
| `dev` / `stop` / `restart` / `logs` | Arranca, detiene, reinicia o sigue los registros de Compose. |
| `migrate` / `seed` / `check` | Aplica migraciones, carga la demo o comprueba Django y el estado de las migraciones. |
| `test` / `test-unit` / `test-api` | Ejecuta pytest completo, las pruebas de aplicaciones y arquitectura, o las de REST. |
| `test-functional` | Ejecuta los recorridos Selenium y las capturas REST. |
| `test-bdd` / `test-newman` | Contrasta la especificación Gherkin con las solicitudes Postman o ejecuta las colecciones en Newman. |
| `coverage` / `openapi` / `validate` | Genera cobertura, regenera OpenAPI o ejecuta las comprobaciones integrales. |

Los informes JUnit, Newman y las capturas se generan en `tmp/`. La cobertura queda en `coverage.xml` y `htmlcov/`. Se conservan los alias `up`, `functional-test`, `functional-report`, `sonar`, `collectstatic`, `shell`, `down`, `clean` y `reset`. `functional-report` genera `tmp/lab06-junit.xml` para SonarQube. Para `sonar`, define `SONAR_TOKEN` en el entorno o en `.env.sonar.env` al usar Make.

### Configuración local y solución de problemas

- **Puerto ocupado.** Cambia `DEV_PORT` en `.env.compose` y vuelve a ejecutar `dev`. Compose publica Django en loopback. Para abrir PostgreSQL desde el host usa `docker compose --env-file .env.compose exec db psql -U conecta -d conecta_unsa`.
- **Configuración.** `.env.compose` se genera a partir de `.env.compose.example` con una clave Django y una contraseña de demo aleatorias. El archivo se conserva entre ejecuciones. Si deseas verificar Google, añade `GOOGLE_CLIENT_ID` y `GOOGLE_CLIENT_SECRET` a ese archivo. Django registra el correo local en consola y las pruebas lo guardan en memoria.
- **Datos persistentes.** PostgreSQL de desarrollo conserva el volumen `pgdata`; las imágenes subidas quedan en `media/` del repositorio montado. El arranque completa valores base faltantes y respeta los existentes. `seed` prepara las cuentas y registros reservados de la demo con la contraseña local. Para recuperar espacio de contenedores, usa `down` o `clean`. `reset` elimina el volumen de desarrollo cuando decides ejecutarlo con `RESET_DATA=1`.
- **Pruebas aisladas.** Compose usa otro servicio PostgreSQL sin puerto publicado y con almacenamiento efímero. Las pruebas crean su propia base por contenedor. Selenium requiere acceso a los recursos públicos de tipografía e iconografía que emplean las pantallas.
- **Dudas al arrancar.** Revisa `logs db web` en PowerShell con `.dev.ps1 logs db web`, o `make logs` en Linux. Comprueba que Docker esté iniciado y que pueda descargar las imágenes oficiales en el primer arranque. Los comandos reutilizan la imagen mientras se mantengan el Dockerfile, las dependencias y sus archivos de bloqueo.

[Evidencias del Bloque 11](docs/evidencias/practica-08/bloque-11/)

---

> Rediseño del servicio institucional de comunicación y acceso a oportunidades laborales
> para egresados de la Universidad Nacional de San Agustín.
> Hackathon Becas BCP — 3ra Edición · **Equipo 43 - Zenit**.

Pasar de *"enviar todo a todos"* a **comunicación pertinente, organizada y administrable**:
difusión segmentada por carrera, convocatorias transparentes y estandarizadas, y menos carga
operativa para la Bolsa de Trabajo — sin IA, con software público.

---

## 📚 Documentación de planificación

| Documento | Contenido |
|---|---|
| [propuesta.md](propuesta.md) | Problema público, insight, valor, principios de diseño |
| [stack-conecta-unsa.md](stack-conecta-unsa.md) | Stack: Django + PostgreSQL + Alpine/Tailwind + Docker |
| [arquitectura.md](arquitectura.md) | ADR: monolito modular Django, alternativas evaluadas, config-as-data, camino evolutivo |
| [taxonomia-unsa.md](taxonomia-unsa.md) | 3 Áreas → 16 Facultades → 43 Carreras (base de segmentación) |
| [modelo-datos.md](modelo-datos.md) | Convocatoria: 8 tipos, campos legales (Perú), 3 niveles de formulario, transparencia |
| [matching.md](matching.md) | 3 filtros (estado×tipo · carrera · perfil de talento), elegibilidad, demo |
| [flujo-admin.md](flujo-admin.md) | Estados, alertas, duplicados (pg_trgm), semáforo de confianza |
| [auth-roles.md](auth-roles.md) | Estudiante/Egresado (auto-registro) · Administrativo · Empresa (RUC + reclutador) |
| [perfil-preferencias.md](perfil-preferencias.md) | Perfil (2 orígenes), preferencias, credencial verificable opt-in |
| [notificaciones.md](notificaciones.md) | Resumen semanal · envío real con Resend · campana in-app |
| [branding.md](branding.md) | Tokens granate, Inter, logo, sistema visual (gov-digital) |
| [landing-audit.md](landing-audit.md) | Auditoría UI/UX + estructura final de la landing |
| [deploy.md](deploy.md) | Railway (manual, Hobby), Postgres, env vars, dominio grellox.com |
| [proyecto.md](proyecto.md) | Equipo, integrantes, entregables de la hackathon |
| [paginas.md](paginas.md) | Especificación de las 4 pantallas + mockups en `paginas/` |
| [SEED.md](SEED.md) | **Siembra de datos**: `seed_demo`, empresas reales + logos/banners, cuentas y credenciales de demo |
| [A-PRODUCCION.md](A-PRODUCCION.md) | **Checklist para subir a producción** (complementa `deploy.md`): commit de imágenes, env vars, sembrar la BBDD |

---

## 🖥️ Pantallas (mockups en `paginas/`)

1. **Landing institucional** — pública (ver auditoría).
2. **Dashboard del egresado** — convocatorias pertinentes, preferencias, resumen semanal.
3. **Panel administrativo** — bandeja, validación, métricas (template a medida + Django Admin).
4. **Flujo empresa → validación → difusión** — blueprint operativo.

---

## ⚙️ Stack

Django · PostgreSQL · HTML + Alpine.js + Tailwind (CDN) · Resend (correo) ·
Docker Compose (local) · Railway (deploy).

---

## 📐 Especificaciones (Spec-Driven Development)

La implementación se guía por [`specs/`](specs/) — la capa accionable y verificable:

- [`specs/constitucion.md`](specs/constitucion.md) — principios, convención EARS, orden de ejecución, DoD.
- **Transversales:** glosario · modelo-datos canónico · requisitos no funcionales · estrategia de pruebas · seed-demo.
- **13 features** (`00-fundacion` … `12-panel-admin`), cada una con `requirements.md` (qué + EARS), `design.md` (cómo), `tasks.md` (pasos).
- [`specs/_template/`](specs/_template/) — plantilla para nuevas features.
- [`specs/plan-paralelo.md`](specs/plan-paralelo.md) — playbook para construir con **sub-agentes en paralelo** (olas + sync gates).
- [`specs/prompt-implementacion.md`](specs/prompt-implementacion.md) — **prompt maestro** para implementar todo (modo orquestado / secuencial).

Los 15 docs de la raíz son la **capa de decisiones/referencia**; las specs los referencian, no los duplican.

## 🚦 Estado

**Planificación + especificación (SDD) completas.** Siguiente paso: ejecutar `00-fundacion`
(inicializar el proyecto Django) y avanzar feature por feature en orden.
