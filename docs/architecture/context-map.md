# Context Map de CONECTA UNSA

Práctica 08 · Issue #33 · Responsable asignado: Cristhianepcc. El [Bloque 6](../evidencias/practica-08/auditoria.md) consolidó el mapa técnico. Sus [cuatro decisiones provisionales](plan-migracion.md#decisiones-provisionales-pendientes-de-ratificación) quedan para ratificación del equipo.

## Fronteras y ownership

La implementación delimita **siete bounded contexts** y una capa anticorrupción para el padrón. Las apps Django siguen siendo las unidades de instalación y migraciones. La frontera de negocio se define por la propiedad de datos y decisiones, incluso cuando dos contextos comparten proceso y base de datos.

| Contexto / app | Responsabilidad y lenguaje ubicuo | Entidades, datos y reglas propios | Ofrece / consume |
| --- | --- | --- | --- |
| **Configuración operativa** / Core | Configuración-como-datos, matriz de elegibilidad, pesos, parámetros legales y allowlist. | ParametroLegal, PesoTransparencia, ReglaElegibilidad y AdminAllowlist. Administra valores, códigos y consultas tipadas. Matching decide cómo aplicar elegibilidad, Convocatorias cómo aplicar reglas y Usuarios cómo resolver el rol. | Ofrece C01, C02, C03 y códigos de catálogo sin ORM. Consume únicamente su persistencia. |
| **Taxonomía académica** / Taxonomía | Área, Facultad, Carrera, GrupoAfin, carrera activa y expansión. | Posee el catálogo académico, sus IDs y la regla que convierte selecciones en un conjunto finito y único de carreras activas. | Ofrece C04. Consume su persistencia. |
| **Identidad y Talento** / Usuarios | Cuenta, rol, perfil de talento, consentimiento, estado académico, credencial verificada o autodeclarada, preferencias y credencial pública. | Posee la identidad local, Perfil, PerfilTalento y Credencial. Asigna rol a partir de identidad y allowlist, verifica titularidad y aplica consentimiento, privacidad y opt-in. Conserva referencias a carreras por ID. | Ofrece C05, C06 y C07. Consume C03, C04, C16 y los códigos de configuración. |
| **Empresas** / Empresas | Empresa registrada, empresa referencial, reclutador, activación, verificación, completitud. | Posee Empresa, Reclutador, RUC único, estado de activación, vínculo único y reglas del badge. El registro coordina la cuenta y el vínculo. | Ofrece C08. Consume C05 para aprovisionar la cuenta de reclutador. |
| **Convocatorias** / Convocatorias | Convocatoria, publicación, observación, ventana de vigencia, alerta, transparencia, interacción y postulación externa. | Posee Convocatoria, InteraccionConvocatoria y los vínculos con carreras objetivo. Valida niveles, aplica máquina de estados y semáforo, calcula alertas, vistas y guardados, y retiene el medio de postulación. | Ofrece C09 a C13. Consume C02, C04, C08 y códigos de configuración. |
| **Matching** / Matching | Elegibilidad por estado y carrera, recomendación, afinidad, compatibilidad, motivo y alcance. | Posee las políticas de ranking y sus proyecciones calculadas. Actualmente carece de tablas de negocio propias y la propuesta mantiene el cálculo a partir de datos publicados por otros contextos. | Ofrece C14. Consume C01, C06 y C09. |
| **Notificaciones** / Notificaciones | Aviso, buzón, comunicado, lectura, resumen y registro de envío. | Posee Notificacion, ResumenSemanalLog y el conjunto de oportunidades incluidas en cada envío. Decide destinatarios operativos según preferencias y elimina repeticiones en el resumen. | Ofrece C15. Consume C07 y C14. El correo saliente es un adaptador de infraestructura. |
| **Integraciones de padrón** / Integraciones | DNI, coincidencia, identidad académica verificada, fuente UNSA. Capa anticorrupción (ACL). | Posee la traducción del padrón a un resultado de consulta local. El padrón es una fuente externa al modelo de talento. En la implementación actual, el proveedor es un diccionario demo. Usuarios persiste el resultado del alta. | Ofrece C16 a Usuarios y a su adaptador HTTP. Consume C04 para resolver una carrera activa. |

La **composición Django** enlaza vistas y consultas de portada, detalle enriquecido y dashboards. **Core puede conservar la orquestación administrativa** en su capa de presentación. Esa entrada verifica el actor y coordina los contratos de moderación y aviso. **Convocatorias es propietaria de las reglas, transiciones y decisiones de moderación**. La orquestación queda separada del contexto Configuración operativa, que solo publica configuración. Los nombres y namespaces de las URLs se conservan.

El glosario vigente aporta el vocabulario de dominio. Los IDs de carrera, cuenta, empresa y convocatoria conservan su identidad al cruzar contextos. Las proyecciones de lectura usan el lenguaje del proveedor y la composición puede adaptar nombres para formularios y plantillas. [Glosario](../../specs/glosario.md) · [Contratos internos](contratos-internos.md).

## Relaciones permitidas

Las flechas sólidas representan dependencias entre contextos. Las punteadas muestran composición web y orquestación administrativa, fuera del grafo de negocio. Al observar una convocatoria, la orquestación usa el resultado de Convocatorias para crear el aviso de Notificaciones en la misma transacción si corresponde.

~~~mermaid
flowchart LR
    CFG["Configuración operativa"]
    TAX["Taxonomía académica"]
    USR["Identidad y Talento"]
    EMP["Empresas"]
    CON["Convocatorias"]
    MAT["Matching"]
    NOT["Notificaciones"]
    INT["Integraciones de padrón, ACL"]
    UI["Composición Django y orquestación administrativa de Core"]

    USR -->|C03| CFG
    USR -->|C04| TAX
    USR -->|C16| INT
    INT -->|C04| TAX
    EMP -->|C05| USR
    CON -->|C02| CFG
    CON -->|C04| TAX
    CON -->|C08| EMP
    MAT -->|C01| CFG
    MAT -->|C06| USR
    MAT -->|C09| CON
    NOT -->|C07| USR
    NOT -->|C14| MAT

    UI -.->|C04| TAX
    UI -.->|C05| USR
    UI -.->|C08| EMP
    UI -.->|C10 a C13| CON
    UI -.->|C14| MAT
    UI -.->|C15| NOT
~~~

Usar un contrato convierte al proveedor en autoridad sobre su parte del modelo. Por ejemplo, Empresas decide si una organización está activa y verificada, y Convocatorias combina esos datos con sus propias reglas de publicación. Matching consume una proyección de la convocatoria. El enriquecimiento del detalle combina Convocatorias y Matching en composición y mantiene la única dirección entre ambos contextos de Matching hacia Convocatorias. Los códigos puros que comparten varios contextos se publican con la configuración. Su lista de valores es un contrato, y cada contexto conserva sus decisiones sobre esos valores.

## Flujos que atraviesan el mapa

| Flujo | Secuencia implementada y resultado |
| --- | --- |
| Perfil de primer ingreso | Usuarios recibe el alta, consulta el padrón y, si corresponde, el catálogo. Usuarios persiste carrera principal por ID, estado y consentimiento. Integraciones entrega evidencia de identidad, y Taxonomía posee el ID canónico. |
| Alta y reenvío desde Empresas | Composición recibe la operación de la interfaz y delega a Convocatorias. El proveedor valida la identidad de empresa con C08, la selección con C04 y las reglas con C02. Devuelve estado, desglose y errores para pintar el mismo flujo. |
| Detalle y paneles | Composición pide detalle e interacciones con C11, y compatibilidad con C14. Para empresa cruza C08, C12 y C14 para obtener métricas y alcance. La portada cruza C12 con jerarquía de C04. |
| Moderación | La orquestación administrativa puede permanecer en Core. Verifica el actor con C05, delega la decisión de negocio a Convocatorias por C13 y resuelve el destinatario mediante C08. Si existe reclutador vinculado, invoca C15 dentro de la misma transacción que guarda la observación. |
| Resumen periódico | Notificaciones usa C07 para obtener los destinatarios habilitados, C14 para conocer las oportunidades vigentes pertinentes y su propio registro para excluir IDs ya enviados. La entrega final usa el backend de correo configurado. |

Las rutas del [Bloque 1](../api/contratos-v1.md) son contratos HTTP futuros. Los contratos de este mapa son llamadas Python locales y pueden servir tanto a las vistas HTML existentes como a esos adaptadores HTTP. La [arquitectura física](arquitectura-objetivo.md) define el alojamiento de cada responsabilidad.
