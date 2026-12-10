# Diagnóstico de la arquitectura actual

Práctica 08 · Bloque 2 · #33 · Responsable asignado: Cristhianepcc.

Base de inspección: development, commit 570fd1a (PR #37). El hallazgo #33 es una brecha de documentación. Los issues #25 al #32 describen cambios de código para etapas posteriores.

## Módulos y reglas implementadas

El proyecto registra ocho apps propias, sirve HTML con Django, utiliza Django Admin para la operación y se conecta a PostgreSQL. La migración de Core habilita pg_trgm, que el flujo de convocatorias usa para detectar similitudes. La ruta JSON de DNI está implementada y los 33 contratos v1 pertenecen al diseño REST. [Configuración](../../conecta_unsa/settings.py#L69) · [Rutas](../../conecta_unsa/urls.py#L44) · [PostgreSQL](../../docker-compose.yml#L4) · [Extensión](../../apps/core/migrations/0002_pg_trgm.py#L13) · [Diseño REST](../api/contratos-v1.md).

| App | Responsabilidad y datos actuales | Reglas y evidencia |
| --- | --- | --- |
| Core | Configuración persistida, portada pública, panel de revisión y comandos de semillas. Modelos ParametroLegal, PesoTransparencia, ReglaElegibilidad y AdminAllowlist. | Lectura de parámetros con fallback y métricas sobre publicaciones vigentes. La bandeja compone alertas, filtros y acciones de Convocatorias. [Modelos](../../apps/core/models.py) · [Portada](../../apps/core/services.py#L33) · [Panel](../../apps/core/views.py#L49). |
| Taxonomía | Área, Facultad, Carrera y GrupoAfin. Admin y semilla de catálogo. | Expande una selección a carreras activas, sin duplicados. La jerarquía usa relaciones propias con protección de borrado. [Modelos](../../apps/taxonomia/models.py) · [Expansión](../../apps/taxonomia/services.py#L12) · [Spec 01](../../specs/01-taxonomia/requirements.md). |
| Usuarios | Cuenta Django, Perfil, PerfilTalento y Credencial. Login, rol, consentimientos, preferencias y credencial pública, además del dashboard del egresado. | El rol se resuelve desde la identidad y allowlist. Completar perfil consulta el padrón y aplica el resultado verificado o un estado y carrera autodeclarados. La credencial compartible es opt-in. [Rol](../../apps/usuarios/services.py#L33) · [Alta](../../apps/usuarios/views.py#L132) · [Modelos](../../apps/usuarios/models.py) · [Specs 02 y](../../specs/02-autenticacion/requirements.md) [07](../../specs/07-perfil-credencial/requirements.md). |
| Empresas | Empresa y Reclutador, activación, registro vinculado a una cuenta, imágenes y panel de empresa. | RUC único, un reclutador por empresa, registro en pendiente, publicación para empresa activa y badge cuando hay reclutador. [Modelos](../../apps/empresas/models.py) · [Registro y métricas](../../apps/empresas/services.py) · [Specs 03 y](../../specs/03-empresas/requirements.md) [11](../../specs/11-dashboard-empresa/requirements.md). |
| Convocatorias | Convocatoria e InteraccionConvocatoria. Publicación, validación, transición, detalle, guardado e historial. | Campos por tipo, parámetros de pago y jornada, transparencia, alertas, semáforo y caducidad. Postular registra la vista y entrega un medio externo. [Validación](../../apps/convocatorias/services.py) · [Flujo](../../apps/convocatorias/flujo.py) · [Interacciones](../../apps/convocatorias/interacciones.py) · [Specs 04 y](../../specs/04-convocatorias/requirements.md) [06](../../specs/06-flujo-admin/requirements.md). |
| Matching | Motor de elegibilidad, afinidad, compatibilidad y alcance. Su app carece de modelos de negocio persistidos propios. | Filtra publicadas vigentes por estado, carrera y silencios. Ordena por puntaje, transparencia e ID descendentes. El porcentaje de compatibilidad es un cálculo distinto del puntaje. [Servicios](../../apps/matching/services.py) · [Modelos](../../apps/matching/models.py) · [Specs 05 y](../../specs/05-matching/requirements.md) [13](../../specs/13-vigencia-feed/requirements.md). |
| Notificaciones | Notificacion y ResumenSemanalLog, buzón, comunicados y resumen por correo. | Separa comunicados de tipo general, excluye oportunidades ya enviadas y omite cuentas sin correo, con frecuencia ninguna o sin novedades. El comando actual agrupa todas las frecuencias habilitadas. [Modelos](../../apps/notificaciones/models.py) · [Servicios](../../apps/notificaciones/services.py) · [Spec 08](../../specs/08-notificaciones/requirements.md). |
| Integraciones | Adaptador de padrón y consulta de DNI. El padrón demo usa datos en memoria y resuelve la carrera con Taxonomía. | Valida formato y devuelve coincidencia cuando existe una carrera activa. La vista actual usa sesión Django. [Vista](../../apps/integraciones/views.py) · [Adaptador](../../apps/integraciones/padron.py) · [Pruebas](../../apps/integraciones/tests.py). |

## Dependencias directas y ciclos

Las flechas van del consumidor al proveedor. El diagrama muestra imports de producción entre apps, incluidos los diferidos dentro de funciones. Los comandos de semillas y las relaciones implícitas de Django se detallan debajo.

~~~mermaid
flowchart LR
    COR["Core"]
    TAX["Taxonomía"]
    USR["Usuarios"]
    EMP["Empresas"]
    CON["Convocatorias"]
    MAT["Matching"]
    NOT["Notificaciones"]
    INT["Integraciones"]
    COR -->|portada y revisión| CON
    COR -->|categorías| TAX
    COR -->|permiso de panel| USR
    USR -->|allowlist y códigos| COR
    USR -->|perfil y selectores| TAX
    USR -->|alta de perfil| INT
    USR -->|historial y guardados| CON
    USR -->|dashboard| MAT
    EMP -->|perfil y rol de reclutador| USR
    EMP -->|vistas y métricas| CON
    EMP -->|alcance| MAT
    CON -->|parámetros y pesos| COR
    CON -->|modelo y permiso de publicación| EMP
    CON -->|carreras objetivo| TAX
    CON -->|detalle enriquecido| MAT
    CON -->|aviso de observación| NOT
    MAT -->|reglas ORM| COR
    MAT -->|candidatas ORM| CON
    MAT -->|perfiles ORM| USR
    NOT -->|feed| MAT
    NOT -->|destinatarios ORM| USR
    INT -->|carrera activa| TAX
~~~

- **Convocatorias ↔ Matching (#29, #32).** El detalle importa compatibilidad y puntaje de Matching, mientras Matching importa Convocatoria. También existe un camino adicional Convocatorias → Notificaciones → Matching → Convocatorias. El import de Notificaciones dentro del hook aplaza la resolución del ciclo entre apps. [Detalle](../../apps/convocatorias/views.py#L12) · [Candidatas](../../apps/matching/services.py#L14) · [Hook](../../apps/convocatorias/flujo.py#L159).
- **Core ↔ Convocatorias (#26, #27).** Core lee modelos de Convocatorias para la portada y sus vistas importan el flujo de revisión. Convocatorias consume parámetros y pesos de Core. El panel sí necesita coordinar un caso de uso de moderación. El acoplamiento evitable es que la configuración y el panel obtengan datos o ejecuten reglas mediante internals de Convocatorias. [Servicios Core](../../apps/core/services.py#L33) · [Panel](../../apps/core/views.py#L49) · [Pesos y parámetros](../../apps/convocatorias/services.py#L9).
- **Empresas ↔ Convocatorias (#25, #28).** La presentación de Empresas importa un ModelForm, flujo, estados y reglas de Convocatorias, y su panel navega relaciones inversas. Convocatorias usa el ORM de Empresa y su estado/verificación para decidir el destino del envío. [Vistas Empresas](../../apps/empresas/views.py#L5) · [Modelo](../../apps/convocatorias/models.py#L54) · [Semáforo](../../apps/convocatorias/flujo.py#L107).
- **Usuarios ↔ Core y Usuarios ↔ Matching (#26, #30, #32).** La vista administrativa utiliza el decorador de Usuarios y la resolución de rol accede a la allowlist ORM de Core. El dashboard de Usuarios invoca Matching, y Matching usa la relación inversa a PerfilTalento y un import directo para contar alcance. Usuarios además usa Carrera en modelos, formularios, demo y preferencias. [Decorador de panel](../../apps/core/views.py#L6) · [Allowlist](../../apps/usuarios/services.py#L29) · [Dashboard](../../apps/usuarios/views.py#L200) · [Alcance](../../apps/matching/services.py#L190).
- **Cruces implícitos y operativos (#26, #29, #31).** Core cuenta carreras y áreas atravesando convocatorias, y Empresas construye agregados leyendo convocatorias, interacciones y alcance. Notificaciones resuelve el reclutador desde una instancia de Convocatoria y recorre el usuario, sus resúmenes y sus convocatorias en ORM. Los comandos seed_demo y seed_elegibilidad coordinan semillas en más de una app. El comando de comunicado institucional lee perfiles directamente. [Portada](../../apps/core/services.py#L46) · [Métricas de empresa](../../apps/empresas/services.py#L57) · [Resumen](../../apps/notificaciones/services.py#L42) · [Semilla demo](../../apps/core/management/commands/seed_demo.py#L19) · [Semilla de elegibilidad](../../apps/matching/management/commands/seed_elegibilidad.py#L9) · [Comunicado](../../apps/notificaciones/management/commands/mensaje_institucional.py#L13).

Son **ciclos de dependencias entre apps**. La inspección encuentra imports diferidos y relaciones inversas, pero no demuestra un fallo de importación al arrancar. El coste verificable de acoplamiento es que un cambio en modelos, formularios o reglas internos de un módulo alcanza a consumidores con otra responsabilidad.

## Asociaciones ORM entre módulos

| Relación actual | Cardinalidad y comportamiento de borrado de Django | Uso que debe conservarse |
| --- | --- | --- |
| Convocatoria.empresa → Empresa (#28) | FK obligatoria con PROTECT. | Identidad de la empresa, propiedad para edición, empresa referencial, badge y métricas. [Modelo](../../apps/convocatorias/models.py#L54). |
| Convocatoria.carreras_objetivo → Carrera (#28) | M2M opcional, tabla intermedia implícita. Django elimina el vínculo al borrar una carrera o convocatoria. | Conjunto de carreras objetivo, segmentación y agregados de portada. [Modelo](../../apps/convocatorias/models.py#L104). |
| PerfilTalento.carrera → Carrera (#30) | FK nullable con PROTECT. | Se admite perfil sin carrera. La carrera principal controla el filtro y el alcance. [Modelo](../../apps/usuarios/models.py#L112). |
| PerfilTalento.carreras_extra → Carrera (#30) | M2M opcional, tabla intermedia implícita. | El filtro por carreras admite las preferencias extra si existe carrera principal. [Modelo](../../apps/usuarios/models.py#L129) · [Filtro actual](../../apps/matching/services.py#L124). |
| ResumenSemanalLog.convocatorias → Convocatoria (#31) | M2M, tabla intermedia implícita. Si se elimina una convocatoria se pierde su asociación y permanece el log. | Auditoría de envíos y exclusión de oportunidades ya comunicadas. [Modelo](../../apps/notificaciones/models.py#L41) · [Lectura](../../apps/notificaciones/services.py#L55). |
| Reclutador.usuario, InteraccionConvocatoria.usuario, Notificacion.usuario y ResumenSemanalLog.usuario → cuenta Django | Una relación 1:1 y tres FK con CASCADE. La identidad es de Usuarios y esos registros son de las apps consumidoras. Perfil y PerfilTalento también apuntan a la cuenta dentro del contexto de identidad. | Unicidad del reclutador, borrado en cascada de sus vínculos y datos operativos ligados a la cuenta, historial y buzón propios. Las relaciones internas de Usuarios quedan en ese contexto. [Reclutador](../../apps/empresas/models.py#L100) · [Interacción](../../apps/convocatorias/models.py#L193) · [Notificaciones](../../apps/notificaciones/models.py#L21) · [Usuarios](../../apps/usuarios/models.py). |

## Smells y límites del diagnóstico

| Principio | Hallazgo y consecuencia |
| --- | --- |
| DDD, propiedad de datos | Consumo directo de modelos y asociaciones ORM permite navegar y filtrar con atributos del proveedor. Eso acopla la semántica de los consumidores a una representación de persistencia ajena (#28, #30, #31, #32). Una FK en PostgreSQL y el acceso a internals mediante Django ORM son decisiones distintas. |
| Clean Architecture, dependencias hacia adentro | Las vistas de Empresas coordinan validaciones, guardan instancias y llaman el flujo interno ajeno. Matching ejecuta consultas ORM y ranking en el mismo servicio. La dirección resultante dificulta ejercer por separado los casos de uso y la política de negocio (#25, #29, #32). |
| SOLID, inversión de dependencias y responsabilidad única | Matching y Convocatorias reutilizan tablas y querysets concretos para leer reglas. El módulo de servicios de Core combina esa configuración con métricas y taxonomía de portada (#26, #27, #32). Hace falta separar las consultas públicas de configuración de la orquestación de pantallas. |
| Límites de transacción y efectos | La vista de Empresas guarda la convocatoria y sus carreras antes de validar Nivel 1 y reglas legales. La observación guarda estado y comentario y luego crea el aviso mediante un hook. Son flujos que requieren pruebas de caracterización antes de cambiar sus puntos de escritura (#25, #29, #31). [Envío](../../apps/empresas/views.py#L136) · [Observación](../../apps/convocatorias/flujo.py#L142). |

### Puntos de compatibilidad para el equipo

- La [spec de Taxonomía, CA-5](../../specs/01-taxonomia/requirements.md#L32) espera impedir el borrado de una carrera referenciada. La implementación protege la carrera principal, pero las M2M limpian sus vínculos al borrar una carrera por la vía normal del ORM. La decisión provisional extiende la restricción de borrado a todas las referencias persistidas. El [plan](plan-migracion.md#decisiones-provisionales-pendientes-de-ratificación) registra este cambio de comportamiento.
- El [inventario del Bloque 1](../api/inventario.md) agrupa COR-02 a COR-05 en Core por la ubicación de su panel, y [COR-04](../api/contratos-v1.md#L97) documenta la revisión en ese grupo. El Context Map asigna las decisiones de revisión a Convocatorias y deja el panel en composición. Se conservan las rutas y los payloads diseñados. Core puede conservar la orquestación administrativa. La atribución de las reglas a Convocatorias queda pendiente de ratificación y se reflejará en el contrato REST al implementar sus adaptadores.
- Los contratos v1 de publicación y edición plantean validación atómica y límites de estado explícitos. Las vistas actuales guardan antes de validar ciertas reglas y la edición verifica la propiedad sin repetir el guard de empresa activa que sí aplica al alta. El rediseño de la capa interna debe caracterizar ambos flujos antes de introducir deliberadamente las reglas v1. [HTML](../../apps/empresas/views.py#L117) · [CON-02 y CON-03](../api/contratos-v1.md#L65).
