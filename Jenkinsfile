pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    environment {
        IMAGE        = "conecta-unsa:${BUILD_NUMBER}"
        DB_CONTAINER = "conecta-ci-db-${BUILD_NUMBER}"
        NET          = "christmas_sonarnet"        // red fija definida en docker-compose.yml (name: sonarnet)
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
                        postgres:16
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
                sh 'mkdir -p tmp'
                sh '''
                    docker run --rm \
                        --network "$NET" \
                        --volumes-from "$JENKINS_CT" -w "$WORKSPACE" \
                        -e DATABASE_URL="$DATABASE_URL" \
                        "$IMAGE" \
                        pytest apps conecta_unsa --junitxml=tmp/unit-tests.xml
                '''
            }
        }

        stage('Pruebas funcionales') {
            steps {
                sh '''
                    docker run --rm \
                        --network "$NET" \
                        --volumes-from "$JENKINS_CT" -w "$WORKSPACE" \
                        -e DATABASE_URL="$DATABASE_URL" \
                        "$IMAGE" \
                        pytest functional_tests --junitxml=tmp/functional-tests.xml
                '''
            }
        }

        stage('Cobertura') {
            steps {
                sh '''
                    docker run --rm \
                        --network "$NET" \
                        --volumes-from "$JENKINS_CT" -w "$WORKSPACE" \
                        -e DATABASE_URL="$DATABASE_URL" \
                        "$IMAGE" \
                        sh -c "coverage erase && coverage run -m pytest && coverage xml -o coverage.xml"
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
