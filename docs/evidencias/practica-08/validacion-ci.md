# Jenkins, SonarQube y evidencias visuales

## Estado comprobado

El equipo aún debe ejecutar Jenkins y obtener el Quality Gate de SonarQube. En el host de la auditoría faltaban Docker y WSL operativo, y los puertos locales de Jenkins y SonarQube carecían de un servicio escuchando. GitHub tampoco publicó comprobaciones para la revisión del bloque. La alternativa local ejecutó Django, PostgreSQL 16, pytest, Selenium y coverage.

El `Jenkinsfile` define checkout, construcción, PostgreSQL, pruebas unitarias/API/Newman y funcionales, cobertura, un análisis de rendimiento JMeter, un análisis pasivo OWASP ZAP, SonarQube y Quality Gate. JMeter y ZAP apuntan a una instancia temporal de Django conectada a la base aislada del job. Esa instancia conserva `DEBUG=False` y desactiva únicamente el redireccionamiento HTTPS porque la red privada de CI no tiene proxy TLS; producción mantiene el redireccionamiento activado por defecto. El `post` elimina esos contenedores y publica los informes. El `Dockerfile` instala Python 3.13, Chromium y su driver. El Compose del repositorio levanta Django y PostgreSQL. La red `christmas_sonarnet` y el contenedor `jenkins_local` son dependencias de la instalación de Jenkins, independientes de ese Compose. [Jenkinsfile](../../../Jenkinsfile) · [Plan JMeter](../../../tests/performance/api-baseline.jmx) · [Verificador JMeter](../../../scripts/verify_jmeter.py) · [Dockerfile](../../../Dockerfile) · [Docker Compose](../../../docker-compose.yml)

## Ejecutar y verificar en la instancia del equipo

1. En el host del agente, comprueba `docker info`, `docker network inspect christmas_sonarnet` y `docker inspect jenkins_local`. Verifica que el agente tenga acceso a Docker y que el montaje de workspace mediante `--volumes-from` corresponda al contenedor configurado.
2. Configura el análisis con la entrada Jenkins `SonarQubeLocal`, el plugin de integración de SonarQube y una credencial de análisis gestionada en el servidor. El scanner debe poder resolver la instancia Sonar desde la red de ejecución.
3. Configura el webhook de SonarQube dirigido a `<URL interna de Jenkins>/sonarqube-webhook/` y verifica su entrega. El Quality Gate del pipeline espera esa notificación.
4. Ejecuta el pipeline sobre el SHA final de `development`. Conserva la vista de etapas, el resultado del job, su SHA y los dos reportes JUnit. Inspecciona el checkout y el código efectivamente analizado antes de considerar el criterio de cada issue.
5. En SonarQube abre el proyecto `conecta-unsa`. Verifica el análisis correspondiente al SHA, conflictos o incidencias y el estado real del Quality Gate. Comparte métricas históricas con el mismo alcance, exclusiones y configuración.

## Alternativa local y escáner

Los comandos del escáner se ejecutan en una copia de trabajo destinada a validación. Configura `DATABASE_URL` con una base aislada PostgreSQL 16 y `EMAIL_BACKEND` con el backend de correo en memoria. Usa Python 3.13, Chromium/Chrome compatible y las dependencias de `requirements.txt`. Proporciona `SONAR_HOST_URL` y `SONAR_TOKEN` mediante las variables de entorno o el gestor de credenciales.

~~~bash
mkdir -p tmp
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate --noinput
python manage.py migrate --check
python -m pytest apps conecta_unsa --junitxml=tmp/unit-tests.xml
python -m pytest functional_tests --junitxml=tmp/functional-tests.xml
python -m coverage run -m pytest
python -m coverage xml -o coverage.xml
sonar-scanner '-Dsonar.python.xunit.reportPaths=tmp/unit-tests.xml,tmp/functional-tests.xml'
~~~

Tras el escaneo revisa el análisis en la interfaz de SonarQube, incluido el Quality Gate del proyecto. La ejecución del comando del escáner por sí sola solo confirma la presentación del análisis. [sonar-project.properties](../../../sonar-project.properties) · [Makefile](../../../Makefile)

## Capturas del equipo

| Interfaz | Pantalla requerida |
| --- | --- |
| Postman | **Collections** con los ocho módulos y **Integraciones → Validación de DNI existente** expandida. |
| Postman | **Rechazar un DNI con formato inválido** con GET, **Scripts → Post-response**, comentarios GIVEN/WHEN/THEN, `pm.test()` y resultado esperado `400`. Siempre oculta cabeceras y variables sensibles. |
| Jenkins | **Stage View** o **Pipeline Overview** de la ejecución en el SHA final, con todas las etapas, job y resultado visibles. |
| SonarQube | **Project Overview** de `conecta-unsa` con Quality Gate y fecha del análisis, más **Measures → Coverage** sobre la misma revisión. |

El escritorio conserva el ZIP de la entrega. La auditoría documental verificó los artefactos de texto y el resultado de Newman. Las dos pantallas de Postman requieren la copia de las imágenes entregadas o una nueva captura de la interfaz. [Instrucciones de captura](../../postman/README.md#capturas-para-la-entrega)
