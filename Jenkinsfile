def ejecutarTareaDjango(String tarea) {
    withEnv(["TAREA_DJANGO=${tarea}"]) {
        sh '''
            docker run --rm --shm-size 256m \
                --network "$NET" \
                --volumes-from "$JENKINS_CT" -w "$WORKSPACE" \
                -e DATABASE_URL="$DATABASE_URL" \
                "$IMAGE" sh scripts/tasks.sh "$TAREA_DJANGO"
        '''
    }
}

pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    environment {
        IMAGE        = "conecta-unsa:${BUILD_NUMBER}"
        DB_CONTAINER = "conecta-ci-db-${BUILD_NUMBER}"
        APP_CONTAINER = "conecta-ci-app-${BUILD_NUMBER}"
        ZAP_REPORT_VOLUME = "conecta-ci-zap-reports-${BUILD_NUMBER}"
        DEPLOY_NET = "conecta-unsa-local"
        DEPLOY_DB_CONTAINER = "conecta-unsa-local-db"
        DEPLOY_APP_CONTAINER = "conecta-unsa-local-app"
        DEPLOY_DB_VOLUME = "conecta-unsa-local-db-data"
        DEPLOY_MEDIA_VOLUME = "conecta-unsa-local-media"
        DEPLOY_STATIC_VOLUME = "conecta-unsa-local-static"
        DEPLOY_IMAGE = "conecta-unsa-local:current"
        DEPLOY_PORT = "8001"
        NET          = "christmas_sonarnet" // Red existente de Jenkins y SonarQube.
        JENKINS_CT   = "jenkins_local"   // container_name de Jenkins (para --volumes-from)
        DATABASE_URL = "postgres://conecta:conecta@conecta-ci-db-${BUILD_NUMBER}:5432/conecta_unsa"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Construccion') {
            steps {
                sh 'docker build -t "$IMAGE" .'
            }
        }

        stage('Base de datos') {
            steps {
                sh '''
                    docker rm -f "$DB_CONTAINER" 2>/dev/null || true
                    docker run -d \
                        --name "$DB_CONTAINER" \
                        --network "$NET" \
                        -e POSTGRES_DB=conecta_unsa \
                        -e POSTGRES_USER=conecta \
                        -e POSTGRES_PASSWORD=conecta \
                        postgres:16.16-bookworm
                '''
                sh '''
                    for i in $(seq 1 30); do
                        docker exec "$DB_CONTAINER" pg_isready -U conecta -d conecta_unsa && exit 0
                        sleep 2
                    done
                    echo "PostgreSQL no estuvo listo a tiempo"
                    exit 1
                '''
            }
        }

        // Los contenedores de prueba montan el workspace de Jenkins con --volumes-from,
        // porque Jenkins corre dentro de Docker y $WORKSPACE no existe en el host.
        stage('Pruebas unitarias, API y Newman') {
            steps {
                script { ejecutarTareaDjango('test-bdd') }
                script { ejecutarTareaDjango('test-apps') }
            }
        }

        stage('Pruebas funcionales') {
            steps {
                script { ejecutarTareaDjango('test-functional') }
            }
        }

        stage('Cobertura') {
            steps {
                script { ejecutarTareaDjango('coverage') }
            }
        }

        stage('Aplicacion para pruebas dinamicas') {
            steps {
                sh '''
                    docker run --rm \
                        --network "$NET" \
                        -e DATABASE_URL="$DATABASE_URL" \
                        -e PYTHON_DOTENV_DISABLED=1 \
                        "$IMAGE" python manage.py migrate --noinput

                    docker rm -f "$APP_CONTAINER" 2>/dev/null || true
                    # The isolated CI network has no TLS proxy; production keeps the default redirect.
                    docker run -d \
                        --name "$APP_CONTAINER" \
                        --network "$NET" \
                        -e DATABASE_URL="$DATABASE_URL" \
                        -e PYTHON_DOTENV_DISABLED=1 \
                        -e DEBUG=False \
                        -e SECURE_SSL_REDIRECT=False \
                        -e ALLOWED_HOSTS="$APP_CONTAINER" \
                        -e SECRET_KEY=ci-only-not-for-production \
                        -e EMAIL_BACKEND=django.core.mail.backends.locmem.EmailBackend \
                        "$IMAGE"

                    for i in $(seq 1 30); do
                        response_code=000
                        response_code=$(docker run --rm --network "$NET" curlimages/curl:8.12.1 \
                            --silent --output /dev/null --write-out '%{http_code}' --max-time 5 \
                            "http://$APP_CONTAINER:8000/api/v1/inicio/") || response_code=000
                        if [ "$response_code" = 200 ]; then
                            exit 0
                        fi
                        sleep 2
                    done
                    docker logs "$APP_CONTAINER"
                    echo "La aplicación no estuvo lista a tiempo"
                    exit 1
                '''
            }
        }

        stage('Rendimiento (JMeter)') {
            steps {
                sh '''
                    mkdir -p tmp
                    docker run --rm \
                        --user "$(stat -c '%u:%g' "$WORKSPACE")" \
                        --network "$NET" \
                        --volumes-from "$JENKINS_CT" -w "$WORKSPACE" \
                        qainsights/jmeter:5.6.3@sha256:966a0af5000480b2d61ce15c50e246098e11f6fb895d56d7b29eb6a72ef51559 \
                        -n -t tests/performance/api-baseline.jmx \
                        -Jhost="$APP_CONTAINER" -Jport=8000 \
                        -Jjmeter.save.saveservice.output_format=csv \
                        -Jjmeter.save.saveservice.print_field_names=true \
                        -j "tmp/jmeter-${BUILD_NUMBER}.log" \
                        -l "tmp/jmeter-${BUILD_NUMBER}.jtl" \
                        -e -o "tmp/jmeter-report-${BUILD_NUMBER}"
                    docker run --rm \
                        --user "$(stat -c '%u:%g' "$WORKSPACE")" \
                        --network "$NET" \
                        --volumes-from "$JENKINS_CT" -w "$WORKSPACE" \
                        "$IMAGE" python scripts/verify_jmeter.py "tmp/jmeter-${BUILD_NUMBER}.jtl"
                '''
            }
        }

        stage('Seguridad dinamica (OWASP ZAP)') {
            steps {
                sh '''
                    docker volume create "$ZAP_REPORT_VOLUME" >/dev/null
                    docker run --rm --user root \
                        --mount "type=volume,source=$ZAP_REPORT_VOLUME,target=/zap-reports" \
                        "$IMAGE" chown 1000:1000 /zap-reports

                    zap_status=0
                    if docker run --rm \
                        --network "$NET" \
                        --mount "type=volume,source=$ZAP_REPORT_VOLUME,target=/zap/wrk" \
                        zaproxy/zap-stable zap-baseline.py \
                        -t "http://$APP_CONTAINER:8000/" \
                        -J "zap-${BUILD_NUMBER}.json" \
                        -r "zap-${BUILD_NUMBER}.html" \
                        -I; then
                        zap_status=0
                    else
                        zap_status=$?
                    fi

                    copy_status=0
                    if docker run --rm \
                        --user "$(stat -c '%u:%g' "$WORKSPACE")" \
                        --volumes-from "$JENKINS_CT" -w "$WORKSPACE" \
                        --mount "type=volume,source=$ZAP_REPORT_VOLUME,target=/zap-reports,readonly" \
                        "$IMAGE" sh -c \
                        "cp /zap-reports/zap-${BUILD_NUMBER}.json tmp/zap-${BUILD_NUMBER}.json && cp /zap-reports/zap-${BUILD_NUMBER}.html tmp/zap-${BUILD_NUMBER}.html"; then
                        copy_status=0
                    else
                        copy_status=$?
                    fi

                    docker volume rm "$ZAP_REPORT_VOLUME"
                    if [ "$copy_status" -ne 0 ]; then exit "$copy_status"; fi
                    exit "$zap_status"
                '''
            }
        }

        stage('SonarQube') {
            steps {
                withSonarQubeEnv('SonarQubeLocal') {
                    sh '''
                        docker run --rm --user root \
                            --network "$NET" \
                            --volumes-from "$JENKINS_CT" -w "$WORKSPACE" \
                            -e SONAR_HOST_URL="$SONAR_HOST_URL" \
                            -e SONAR_TOKEN="$SONAR_AUTH_TOKEN" \
                            sonarsource/sonar-scanner-cli:latest \
                            -Dsonar.working.directory=.scannerwork \
                            -Dsonar.python.xunit.reportPaths=tmp/unit-tests.xml,tmp/functional-tests.xml
                    '''
                }
            }
        }

        stage('Quality Gate') {
            steps {
                timeout(time: 10, unit: 'MINUTES') {
                    waitForQualityGate abortPipeline: true
                }
            }
        }

        stage('Despliegue local (Docker)') {
            steps {
                withCredentials([
                    string(credentialsId: 'conecta-local-secret-key', variable: 'DEPLOY_SECRET_KEY'),
                    string(credentialsId: 'conecta-local-db-password', variable: 'DEPLOY_DB_PASSWORD'),
                    string(credentialsId: 'conecta-local-demo-password', variable: 'DEPLOY_DEMO_PASSWORD')
                ]) {
                    sh '''
                        set +x
                        export SECRET_KEY="$DEPLOY_SECRET_KEY"
                        export POSTGRES_DB=conecta_unsa
                        export POSTGRES_USER=conecta
                        export POSTGRES_PASSWORD="$DEPLOY_DB_PASSWORD"
                        export DATABASE_URL="postgresql://conecta:${DEPLOY_DB_PASSWORD}@${DEPLOY_DB_CONTAINER}:5432/conecta_unsa"
                        export DEBUG=True
                        export DEMO_MODE=True
                        export FRONTEND_DEMO_LOGIN=True
                        export DEMO_PASSWORD="$DEPLOY_DEMO_PASSWORD"
                        export ALLOWED_HOSTS="localhost,127.0.0.1,$DEPLOY_APP_CONTAINER"
                        export CSRF_TRUSTED_ORIGINS="http://localhost:$DEPLOY_PORT,http://127.0.0.1:$DEPLOY_PORT"
                        export MEDIA_ROOT=/app/media
                        export EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
                        export RESEND_API_KEY=
                        export HOME=/tmp
                        export XDG_CACHE_HOME=/tmp/conecta-cache

                        if ! docker network inspect "$DEPLOY_NET" >/dev/null 2>&1; then
                            docker network create "$DEPLOY_NET" >/dev/null
                        fi
                        docker volume create "$DEPLOY_DB_VOLUME" >/dev/null
                        docker volume create "$DEPLOY_MEDIA_VOLUME" >/dev/null
                        docker volume create "$DEPLOY_STATIC_VOLUME" >/dev/null

                        if docker container inspect "$DEPLOY_DB_CONTAINER" >/dev/null 2>&1; then
                            if [ "$(docker inspect --format '{{.State.Running}}' "$DEPLOY_DB_CONTAINER")" != "true" ]; then
                                docker start "$DEPLOY_DB_CONTAINER" >/dev/null
                            fi
                        else
                            docker run -d \
                                --name "$DEPLOY_DB_CONTAINER" \
                                --network "$DEPLOY_NET" \
                                --restart unless-stopped \
                                --mount "type=volume,source=$DEPLOY_DB_VOLUME,target=/var/lib/postgresql/data" \
                                -e POSTGRES_DB \
                                -e POSTGRES_USER \
                                -e POSTGRES_PASSWORD \
                                postgres:16.16-bookworm
                        fi

                        db_ready=false
                        for i in $(seq 1 30); do
                            if docker exec "$DEPLOY_DB_CONTAINER" pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB" >/dev/null; then
                                db_ready=true
                                break
                            fi
                            sleep 2
                        done
                        if [ "$db_ready" != "true" ]; then
                            docker logs "$DEPLOY_DB_CONTAINER"
                            echo "La base persistente de despliegue no estuvo lista a tiempo"
                            exit 1
                        fi

                        docker run --rm \
                            --network "$DEPLOY_NET" \
                            --mount "type=volume,source=$DEPLOY_MEDIA_VOLUME,target=/app/media" \
                            --mount "type=volume,source=$DEPLOY_STATIC_VOLUME,target=/app/staticfiles" \
                            -e SECRET_KEY \
                            -e DATABASE_URL \
                            -e DEBUG \
                            -e DEMO_MODE \
                            -e FRONTEND_DEMO_LOGIN \
                            -e DEMO_PASSWORD \
                            -e ALLOWED_HOSTS \
                            -e CSRF_TRUSTED_ORIGINS \
                            -e MEDIA_ROOT \
                            -e EMAIL_BACKEND \
                            -e RESEND_API_KEY \
                            -e HOME \
                            -e XDG_CACHE_HOME \
                            "$IMAGE" sh -ec \
                            'python manage.py preparar_desarrollo --demo && python manage.py collectstatic --noinput --clear'

                        docker tag "$IMAGE" "$DEPLOY_IMAGE"
                        if docker container inspect "$DEPLOY_APP_CONTAINER" >/dev/null 2>&1; then
                            docker rm -f "$DEPLOY_APP_CONTAINER" >/dev/null
                        fi
                        docker run -d \
                            --name "$DEPLOY_APP_CONTAINER" \
                            --network "$DEPLOY_NET" \
                            --restart unless-stopped \
                            --publish "127.0.0.1:$DEPLOY_PORT:8000" \
                            --mount "type=volume,source=$DEPLOY_MEDIA_VOLUME,target=/app/media" \
                            --mount "type=volume,source=$DEPLOY_STATIC_VOLUME,target=/app/staticfiles" \
                            -e SECRET_KEY \
                            -e DATABASE_URL \
                            -e DEBUG \
                            -e DEMO_MODE \
                            -e FRONTEND_DEMO_LOGIN \
                            -e DEMO_PASSWORD \
                            -e ALLOWED_HOSTS \
                            -e CSRF_TRUSTED_ORIGINS \
                            -e MEDIA_ROOT \
                            -e EMAIL_BACKEND \
                            -e RESEND_API_KEY \
                            -e HOME \
                            -e XDG_CACHE_HOME \
                            "$DEPLOY_IMAGE" \
                            gunicorn conecta_unsa.wsgi --bind 0.0.0.0:8000 --log-file -

                        response_code=000
                        for i in $(seq 1 30); do
                            response_code=000
                            response_code=$(docker run --rm --network "$DEPLOY_NET" curlimages/curl:8.12.1 \
                                --silent --output /dev/null --write-out '%{http_code}' --max-time 5 \
                                "http://$DEPLOY_APP_CONTAINER:8000/api/v1/inicio/") || response_code=000
                            if [ "$response_code" = "200" ]; then
                                echo "Aplicación desplegada en http://localhost:$DEPLOY_PORT/"
                                exit 0
                            fi
                            sleep 2
                        done
                        docker logs "$DEPLOY_APP_CONTAINER"
                        echo "La aplicación desplegada no respondió HTTP 200"
                        exit 1
                    '''
                }
            }
        }
    }

    post {
        always {
            sh 'docker rm -f "$APP_CONTAINER" 2>/dev/null || true'
            sh 'docker rm -f "$DB_CONTAINER" 2>/dev/null || true'
            sh 'docker volume rm "$ZAP_REPORT_VOLUME" 2>/dev/null || true'
            sh 'docker rmi -f "$IMAGE" 2>/dev/null || true'
            junit allowEmptyResults: true,
                  testResults: 'tmp/unit-tests.xml,tmp/functional-tests.xml'
            archiveArtifacts allowEmptyArchive: true,
                artifacts: 'tmp/jmeter-*.log,tmp/jmeter-*.jtl,tmp/jmeter-report-*/*,tmp/jmeter-report-*/**/*,tmp/zap-*.json,tmp/zap-*.html'
        }
    }
}
