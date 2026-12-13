# Auditoría de la documentación técnica

La revisión toma como fuente de verdad las rutas y adaptadores Django, los módulos de negocio, los comandos del repositorio y el esquema OpenAPI versionado. Conserva los documentos de propuesta y las evidencias previas como registro de decisiones y resultados.

| Hallazgo | Consolidación en el README |
| --- | --- |
| El estado del README anterior describía una fase de planificación y la inicialización de Django como siguiente paso. | Se describe el sistema operativo actual, con las dos interfaces, sus contratos y el procedimiento de inicio. |
| El documento de stack histórico proponía un servidor institucional con Nginx y SMTP propio. | `docker-compose.yml` configura desarrollo y pruebas. `railway.json` configura Railpack, migraciones y Gunicorn. El correo saliente de producción dispone del backend SMTP de Resend cuando se configura. |
| El mapa y documentos de refactorización todavía llaman futuros a los contratos REST en algunos pasajes. | El inventario actual usa las 35 operaciones montadas en Django y contrastadas con OpenAPI. Los contratos internos siguen siendo funciones Python. |
| La estructura física objetivo muestra una separación más uniforme que la que existe ahora. | Se documentan paquetes de dominio puros donde existen, acceso directo al ORM propio desde aplicación y adaptadores Django conservados. Las apps, los contextos y la capa de padrón quedan diferenciados. |
| El documento del frontend todavía enlaza a una lista histórica de datos REST ausentes. | Se describe la paridad conseguida con las proyecciones de la rama y se identifican las diferencias deliberadas entre las interfaces. |
| El resultado inicial del entorno solo podía acreditar las pruebas nativas en Windows. | La evidencia posterior del propietario registra `.\dev.ps1 validate` con Docker real. Las pruebas de contenedores en Linux y el resultado remoto de Jenkins quedan pendientes. |

## Verificación

- Las 35 operaciones del README coinciden en método, ruta, identificador y descripción breve con el esquema OpenAPI versionado. Pasaron las ocho pruebas de arquitectura y esquema, incluida la correspondencia entre el esquema y las rutas Django. Se registró un aviso por el directorio `staticfiles/`.
- Se verificaron los enlaces relativos y los destinos del índice. Los cinco SVG se abrieron en fondos claro y oscuro y se comprobó que su contenido quedara dentro del área visible.
- `.\dev.ps1 help` mostró la interfaz de comandos y GNU Make en modo de simulación resolvió las tareas documentadas. La validación con contenedores en Windows procede de la ejecución del propietario registrada en la evidencia del entorno.

## Mejoras registradas

1. Estandarizar los avisos de `staticfiles/` en el entorno de pruebas y actualizar el uso de la interfaz obsoleta de Selenium. La última ejecución aportada por el propietario pasó con ambos avisos.
2. Registrar la ejecución de `validate` en Linux con Docker y publicar la evidencia del pipeline Jenkins y el Quality Gate con el SHA analizado.
3. Revisar el contrato y las garantías del proveedor cuando se disponga de un padrón académico institucional autorizado. El adaptador actual consulta datos de demostración.

[README consolidado](../../../../README.md) · [Evidencia del entorno](../bloque-11/README.md) · [Contratos REST](../../../api/contratos-v1.md)
