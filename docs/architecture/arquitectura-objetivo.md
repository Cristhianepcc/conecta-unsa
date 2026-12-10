# Arquitectura física objetivo

Práctica 08 · Bloque 2 · #33 · Responsable asignado: Cristhianepcc.

## Organización en Django

Se mantiene un único proyecto, un despliegue y una base PostgreSQL 16 según el entorno de referencia del repositorio. Cada app conserva su `AppConfig`, `app_label`, historial de migraciones y URLs públicas. Se introducen paquetes internos cuando exista una responsabilidad concreta para mover. Una app pequeña puede conservar su adaptador como módulo, y Matching puede operar sin modelos ORM. [Settings](../../conecta_unsa/settings.py#L69) · [Docker Compose](../../docker-compose.yml#L4).

~~~text
conecta_unsa/
  settings.py                         # Configuración del runtime
  urls.py                             # Montaje de rutas, namespaces y adaptadores
  composicion/                        # Ensamblaje de vistas y flujos entre contextos
apps/<app>/
  apps.py
  migrations/                         # Historial por app, con dependencias explícitas
  models.py                           # Entrada de descubrimiento de modelos Django
  admin.py                            # Entrada de descubrimiento de Django Admin
  urls.py                             # Entrada de presentación y compatibilidad de rutas
  presentacion/                       # Vistas HTML, formularios y adaptadores HTTP
  aplicacion/
    contratos.py                      # Proyecciones, entradas y resultados públicos
    casos_de_uso.py                   # Comandos y consultas con responsabilidad real
  dominio/                            # Políticas y tipos de negocio escritos en Python
  infraestructura/
    persistencia/                     # Modelos ORM, consultas y escritura de la app
    padron.py o correo.py             # Adaptador externo solo en la app que lo necesita
  templates/<app>/                    # Convención Django APP_DIRS
  management/commands/                # Entradas existentes de administración y cron
~~~

| Capa | Responsabilidad | Dependencias permitidas |
| --- | --- | --- |
| **Presentación** | Interpreta request, contexto de usuario, cookies, CSRF o entrada de comando. Valida formato, compone datos para templates y traduce resultados a HTML, redirecciones o JSON. | Casos de uso de aplicación. La entrada de Django Admin y los formularios que todavía son ModelForm pueden usar modelos de su propia app como adaptación de Django. |
| **Aplicación** | Ejecuta casos de uso, arma proyecciones, fija el límite transaccional y llama contratos de otros contextos según el mapa. | Su dominio y firmas públicas aprobadas. Recibe funciones colaboradoras para lecturas y persistencia cuando hace falta invertir una dependencia. |
| **Dominio** | Aplica políticas como semáforo, transiciones, reglas de elegibilidad y ranking sobre valores de entrada. | Python y tipos de negocio. Sus reglas dependen de valores ya cargados, sin importar ORM, vistas, request, correo ni infraestructura del padrón. |
| **Infraestructura y persistencia** | Mapea entidades y consultas a PostgreSQL y conecta medios externos. Aquí residen querysets, agregados, búsquedas pg_trgm, ORM y adaptadores de correo, padrón y autenticación de framework. | Tipos y firmas de aplicación o dominio que debe implementar. Django puede importar el registro de modelos y admin durante el arranque. |

La dirección de las dependencias se verifica por **imports**. La flecha punteada de la aplicación hacia el adaptador muestra la llamada en ejecución a un colaborador inyectado. Construir el colaborador en composición evita importar sus internals desde el caso de uso.

~~~mermaid
flowchart TB
    WEB["HTML, Admin, CLI y futuros adaptadores REST"]
    ROOT["Composición Django: urls y puntos de ensamblaje"]
    ENTRY["Presentación"]
    USE["Aplicación: casos de uso y contratos"]
    DOMAIN["Dominio: reglas y valores"]
    ADP["Infraestructura: consultas ORM y adaptadores"]
    DB["PostgreSQL 16 y pg_trgm"]
    EXT["Padrón y correo configurado"]

    WEB --> ENTRY
    ROOT --> ENTRY
    ROOT --> ADP
    ENTRY --> USE
    USE --> DOMAIN
    ADP -->|implementa firmas| USE
    ADP -->|mapea valores| DOMAIN
    USE -.->|invoca colaborador inyectado| ADP
    ADP --> DB
    ADP --> EXT
~~~

## Comunicación y encaje con el framework

- **Contratos públicos internos**. El proveedor exporta funciones con entradas de negocio, IDs y DTOs Python pequeños definidos en `aplicacion/contratos.py`. El consumidor importa las firmas y tipos publicados o recibe la función en su ensamblaje. Los adaptadores devuelven valores evaluados. Una lectura que usa filtros de ORM mantiene la consulta en el proveedor y expone los filtros como argumentos. Entre contextos se intercambian valores y resultados en el mismo proceso.
- **Composición**. Cuando una misma pantalla necesita más de un contexto, el proyecto monta un adaptador o enlaza una vista mediante una función. Los namespaces quedan iguales. La vista de empresa usa los formularios de su caso de uso a través del punto de entrada de presentación de Convocatorias. Ese formulario se construye con códigos y opciones recibidos, sin entregar modelos de otro contexto al controlador. La composición de portada, detalle y dashboards queda cerca de la entrada web. Core puede alojar la orquestación del panel administrativo en presentación, separada de Configuración operativa. El panel verifica el actor y coordina contratos públicos. Convocatorias decide las reglas de moderación y persiste las transiciones. Comandos de semillas que coordinan varias apps delegan en puntos de entrada y conservan sus nombres.
- **Ensamblaje mínimo**. Usar funciones y dependencias explícitas. Un puerto con una firma concreta sirve cuando hay dos implementaciones reales o cuando se debe aislar IO de una política. Evitar repositorios genéricos sobre Django ORM y contenedores de inyección. Los modelos pueden conservar ORM, metadatos, restricciones y valores derivados simples. Se extraen las reglas de negocio que necesitan entradas de otros contextos o pruebas aisladas. [Convención existente de Empresas](../../apps/empresas/ARCHITECTURE.md).
- **Autodescubrimiento**. Cada modelo se define una vez en infraestructura y se importa desde el `models.py` raíz (o se mantiene en `models.py` mientras se migra). Preservar nombres de clases, labels y tablas. Registrar Django Admin en `admin.py`, delegando a la presentación propia. Mantener importables los paths usados por migraciones históricas y preservar señales existentes donde correspondan, como la creación de Perfil al crear una cuenta. Las integraciones con allauth, auth de Django y el adaptador actual de DNI conservan sus puntos de entrada.
- **Transacciones**. Cada comando actualiza los registros del contexto que posee la regla. Para registro de empresa y aprovisionamiento de cuenta, la aplicación compone C05 y su propio guardado bajo la transacción existente. Para observar, la orquestación administra una transacción PostgreSQL que incluye C13 y C15 cuando la empresa tiene reclutador vinculado. Si falla la escritura del aviso, se revierte la observación y su comentario. Si no hay reclutador, puede confirmarse la observación sin aviso. Esta decisión provisional requiere ratificación. El envío de correo del resumen conserva su límite de entrega separado.

## Referencias entre contextos y preservación de datos

1. Introducir primero contratos y adaptar consumidores manteniendo las columnas y tablas actuales. Este paso permite comprobar la paridad sin tocar datos antes de cambiar relaciones.
2. Representar las referencias de negocio entre contextos como IDs escalares del tipo de la PK proveedora. Retener la nulabilidad de carrera principal y la obligatoriedad de empresa. Reemplazar cada M2M cruzada por una tabla hija propia con unicidad del par de IDs e índices acordes con sus búsquedas. Las asociaciones dentro del mismo contexto pueden conservar Django ORM, con la política de borrado indicada en el punto siguiente.
3. **Mantener integridad en PostgreSQL**. Conservar la FK física o recrearla explícitamente. Para Empresa se preserva PROTECT. Para Carrera se propone restringir el borrado mientras permanezca una referencia, incluidas carrera principal, preferencias, carreras objetivo y grupos afines. La restricción se aplica en el lado de Carrera. Borrar un perfil, una convocatoria o un grupo puede limpiar sus asociaciones propias. Durante la transición se controla el borrado antes de que el ORM limpie las M2M y se verifica que las restricciones de PostgreSQL bloqueen referencias concurrentes. El administrador debe recibir un error de negocio comprensible.
4. **Coordinar el estado de Django y el DDL**. Inspeccionar nombres, tipos, índices, secuencias y restricciones de la base objetivo. Para una columna de FK como empresa_id es posible reutilizarla mediante un cambio de estado cuidadosamente definido con `SeparateDatabaseAndState` y, si es necesario, DDL explícito. Para las uniones, preferir expansión y copia verificable si se cambian tablas. Las migraciones nuevas leen modelos históricos con `apps.get_model`. Una modificación de tablas debe incluir dependencias de migración pertinentes aunque los imports de aplicación ya sean acíclicos.
5. **Conservar las referencias necesarias a cuentas Django**. Mantener provisionalmente los vínculos a `AUTH_USER_MODEL` que sostienen autenticación, resolución de identidad y compatibilidad del Admin y del ORM. Los contratos entre contextos siguen intercambiando `usuario_id`. El plan no exige convertir los vínculos existentes de Usuarios, Empresas, Convocatorias o Notificaciones a campos escalares. Cualquier migración de estas referencias requiere una necesidad concreta y una revisión separada de unicidad, cascadas y puntos de entrada.
6. **Garantizar convivencia y recuperación**. Durante la transición, sincronizar escrituras en la misma transacción o detener escrituras de la funcionalidad durante el corte. Copiar por lotes reiterables, reconciliar pares exactos de IDs y huérfanos, y validar restricciones antes de cambiar lectores. Mantener el esquema previo hasta demostrar paridad y verificar la recuperación. Quitar tablas o columnas antiguas en otra migración. Las acciones, riesgos y verificaciones están en el [plan de migración](plan-migracion.md).

El principal intercambio es mantener la integridad compartida de PostgreSQL a costa de dependencias explícitas de esquema entre tablas. La alternativa de verificar solo desde aplicación elimina esas FK, pero exige coordinar escrituras, borrados y concurrencia en todos los puntos de entrada. Para el monolito actual se prefieren restricciones PostgreSQL con límites claros en los modelos Python. [Migraciones Django](https://docs.djangoproject.com/en/6.0/topics/migrations/) · [Operaciones de migración](https://docs.djangoproject.com/en/6.0/ref/migration-operations/) · [ALTER TABLE de PostgreSQL 16](https://www.postgresql.org/docs/16/sql-altertable.html).
