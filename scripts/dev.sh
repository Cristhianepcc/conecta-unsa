#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
# Conserva las rutas internas de los contenedores cuando Bash pertenece a Git for Windows.
export MSYS2_ARG_CONV_EXCL='*'

help() {
    cat <<'EOF'
make <comando> | .\dev.ps1 <comando> · PowerShell usa dev por defecto

  help                 Muestra esta ayuda.
  setup                Comprueba Docker y prepara la configuración e imagen local.
  dev / up             Prepara, migra y sirve la aplicación.
  build                Construye la imagen de Django y de las herramientas.
  stop                 Detiene los servicios y conserva los datos.
  restart              Reinicia el entorno y aplica las migraciones pendientes.
  logs                 Sigue los registros (Ctrl+C para salir).
  migrate              Aplica las migraciones al PostgreSQL de desarrollo.
  seed                 Carga la demostración local.
  check                Comprueba Django, modelos y migraciones pendientes.
  test                 Ejecuta la suite completa en PostgreSQL de pruebas.
  test-unit            Ejecuta pruebas de aplicaciones y arquitectura.
  test-api             Ejecuta las pruebas REST, OpenAPI y Newman.
  test-functional      Ejecuta las pruebas Selenium (functional-test es un alias).
  test-bdd             Comprueba la correspondencia de Gherkin y Postman.
  test-newman          Ejecuta las ocho colecciones en una base de pruebas.
  coverage             Genera cobertura en consola, XML y HTML.
  openapi              Regenera y valida docs/openapi.yaml.
  validate             Verifica el entorno, OpenAPI, BDD y la suite de pytest.

  functional-report    Genera tmp/lab06-junit.xml para SonarQube.
  sonar                Ejecuta SonarScanner con SONAR_TOKEN.
  collectstatic        Recopila estáticos.
  shell                Abre la consola de Django.
  down / clean         Retira contenedores y redes y conserva los volúmenes.
  reset                Borra el volumen local. Requiere RESET_DATA=1.
EOF
}

command_name=${1:-dev}
if (( $# )); then shift; fi
case "$command_name" in
    help|-h|--help) help; exit ;;
    up) command_name=dev ;;
    functional-test) command_name=test-functional ;;
    setup|dev|build|stop|restart|logs|migrate|seed|check|test|test-unit|test-api|test-functional|test-bdd|test-newman|coverage|openapi|validate|down|functional-report|sonar|collectstatic|shell|clean|reset) ;;
    *) printf 'Comando desconocido: %s\n' "$command_name" >&2; help >&2; exit 2 ;;
esac

if ! command -v docker >/dev/null || ! docker compose version >/dev/null; then
    printf 'Se requiere Docker con el complemento Docker Compose. Consulta el inicio rápido del README.\n' >&2
    exit 1
fi
if [[ $(docker compose up --help) != *--wait-timeout* ]]; then
    printf 'Actualiza Docker Compose. Se requiere soporte para up --wait y --wait-timeout.\n' >&2
    exit 1
fi
if ! engine=$(docker info --format '{{.OSType}}'); then
    printf 'El motor Docker no está disponible. Inícialo y vuelve a ejecutar el comando.\n' >&2
    exit 1
fi
if [[ ${engine%$'\r'} != linux ]]; then
    printf 'El motor Docker debe usar contenedores Linux.\n' >&2
    exit 1
fi

config=.env.compose
if [[ ! -e "$config" ]]; then
    umask 077
    temp=$(mktemp '.env.compose.tmp.XXXXXX')
    trap 'rm -f -- "$temp"' EXIT
    cat .env.compose.example > "$temp"
    {
        printf '\nSECRET_KEY=%s\n' "$(od -An -N48 -tx1 /dev/urandom | tr -d ' \n')"
        printf 'DEMO_PASSWORD=%s\n' "$(od -An -N18 -tx1 /dev/urandom | tr -d ' \n')"
    } >> "$temp"
    mv -n -- "$temp" "$config"
    umask 022
fi

# Hash de los insumos de la imagen. El código de uso diario se monta desde el repositorio.
CONECTA_DEV_TAG=$(git hash-object --no-filters Dockerfile .dockerignore requirements.txt \
    scripts/postman/package.json scripts/postman/package-lock.json | git hash-object --stdin | tr -d '\r')
export CONECTA_DEV_TAG
if [[ $(uname -s) == Linux ]]; then
    export CONECTA_LOCAL_USER="${CONECTA_LOCAL_USER:-$(id -u):$(id -g)}"
fi
compose() { docker compose --file docker-compose.yml --env-file "$config" "$@"; }

ensure_image() {
    if ! docker image inspect "conecta-unsa-dev:$CONECTA_DEV_TAG" >/dev/null 2>&1; then
        compose build web
    fi
}

start_db() {
    compose up -d --wait --wait-timeout 90 db
}

web_task() {
    ensure_image
    start_db
    compose run --rm --no-deps -T web sh scripts/tasks.sh "$@"
}

test_task() {
    ensure_image
    compose up -d --wait --wait-timeout 90 db-test
    compose run --rm --no-deps -T tests sh scripts/tasks.sh "$@"
}

dev() {
    web_task bootstrap
    compose up -d --no-deps --no-build --wait --wait-timeout 90 web
    compose exec -T web python scripts/smoke_http.py / /app/ /api/v1/inicio/
    local binding port
    binding=$(compose port web 8000 | tr -d '\r')
    port=${binding##*:}
    printf '\nDjango       http://127.0.0.1:%s/\nFrontend     http://127.0.0.1:%s/app/\nOpenAPI      http://127.0.0.1:%s/api/v1/openapi/\nSwagger UI   http://127.0.0.1:%s/api/v1/swagger/\n' \
        "$port" "$port" "$port" "$port"
}

case "$command_name" in
    setup) compose config --quiet; ensure_image ;;
    dev) dev ;;
    build) compose build web ;;
    stop) compose --profile pruebas stop ;;
    restart) compose stop web db; dev ;;
    logs) compose --profile pruebas logs -f "$@" ;;
    migrate|seed|check|collectstatic) web_task "$command_name" "$@" ;;
    test|test-unit|test-api|test-functional|test-newman|coverage|functional-report) test_task "$command_name" "$@" ;;
    test-bdd|openapi)
        ensure_image
        compose run --rm --no-deps -T tests sh scripts/tasks.sh "$command_name" "$@"
        ;;
    validate) dev; web_task check; test_task validate "$@" ;;
    shell) ensure_image; start_db; compose run --rm --no-deps web python manage.py shell "$@" ;;
    down) compose --profile pruebas down ;;
    clean) compose --profile pruebas down --remove-orphans ;;
    reset)
        if [[ ${RESET_DATA:-} != 1 ]]; then
            printf 'Para borrar el volumen local deliberadamente, define RESET_DATA=1.\n' >&2
            exit 2
        fi
        compose --profile pruebas down --volumes --remove-orphans
        ;;
    sonar)
        if [[ -z ${SONAR_TOKEN:-} ]]; then
            printf 'Falta SONAR_TOKEN. Configúralo en el entorno o en .env.sonar.env con Make.\n' >&2
            exit 1
        fi
        host_path=$PWD
        if command -v cygpath >/dev/null; then host_path=$(cygpath -am "$PWD"); fi
        docker run --rm --add-host=host.docker.internal:host-gateway \
            -v "$host_path:/usr/src" -w /usr/src \
            -e "SONAR_HOST_URL=${SONAR_HOST_URL:-http://host.docker.internal:9000}" \
            -e SONAR_TOKEN sonarsource/sonar-scanner-cli:latest
        ;;
esac
