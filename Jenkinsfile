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
        stage('Pruebas unitarias') {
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
    }

    post {
        always {
            sh 'docker rm -f "$DB_CONTAINER" 2>/dev/null || true'
            sh 'docker rmi -f "$IMAGE" 2>/dev/null || true'
            junit allowEmptyResults: true,
                  testResults: 'tmp/unit-tests.xml,tmp/functional-tests.xml'
        }
    }
}
