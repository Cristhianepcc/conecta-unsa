#!/bin/sh
set -eu

task=${1:?Indica la tarea}
shift

if [ "${CONECTA_TEST_DB_POR_CONTENEDOR:-0}" = 1 ]; then
    # Cada ejecución de pytest-django crea y elimina su propia base test_<nombre>.
    export DATABASE_URL="${DATABASE_URL%/*}/conecta_$(hostname)"
fi

test_environment() {
    mkdir -p tmp
    export PYTHON_DOTENV_DISABLED=1
    export RESEND_API_KEY=
    export EMAIL_BACKEND=django.core.mail.backends.locmem.EmailBackend
    export NEWMAN_RESUMEN="${NEWMAN_RESUMEN:-tmp/newman.json}"
    export BLOQUE9_CAPTURAS="${BLOQUE9_CAPTURAS:-tmp/capturas-rest}"
    export BLOQUE9_API="${BLOQUE9_API:-1}"
}

check_django() {
    python manage.py check
    python manage.py makemigrations --check --dry-run
}

openapi() {
    mkdir -p tmp
    generated=$(mktemp tmp/openapi.XXXXXX)
    trap 'rm -f -- "$generated"' EXIT
    python manage.py spectacular --file "$generated" --validate --fail-on-warn
    if [ "$1" = publicar ]; then
        chmod 644 "$generated"
        mv -- "$generated" docs/openapi.yaml
    else
        python - "$generated" docs/openapi.yaml <<'PY'
import sys
from pathlib import Path
from yaml import safe_load

generated, published = (safe_load(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:])
if generated != published:
    sys.exit("OpenAPI difiere de los contratos activos. Ejecuta el comando openapi.")
PY
    fi
}

case "$task" in
    bootstrap) exec python manage.py preparar_desarrollo ;;
    migrate) exec python manage.py preparar_desarrollo --solo-migraciones ;;
    seed) exec python manage.py preparar_desarrollo --demo ;;
    check) check_django; python manage.py migrate --check ;;
    collectstatic) exec python manage.py collectstatic --noinput "$@" ;;
    openapi) openapi publicar ;;
    test-bdd) exec python scripts/validar_bdd.py ;;
    test|test-unit|test-apps|test-api|test-functional|functional-report|test-newman|coverage|validate)
        test_environment
        case "$task" in
            test|test-apps|test-api|test-newman|coverage|validate)
                test -f "${NEWMAN_CLI:?Falta la ruta al ejecutable Newman de la imagen}"
                ;;
        esac
        case "$task" in
            test) exec python -m pytest --junitxml=tmp/tests.xml "$@" ;;
            test-unit) exec python -m pytest apps conecta_unsa/test_arquitectura.py --junitxml=tmp/unit-tests.xml "$@" ;;
            test-apps) exec python -m pytest apps conecta_unsa --junitxml=tmp/unit-tests.xml "$@" ;;
            test-api) exec python -m pytest conecta_unsa/api --junitxml=tmp/api-tests.xml "$@" ;;
            test-functional) exec python -m pytest functional_tests --junitxml=tmp/functional-tests.xml "$@" ;;
            functional-report) exec python -m pytest functional_tests --junitxml=tmp/lab06-junit.xml "$@" ;;
            test-newman) exec python -m pytest conecta_unsa/api/test_postman.py --junitxml=tmp/newman-tests.xml "$@" ;;
            coverage)
                python -m coverage run -m pytest "$@"
                python -m coverage xml -o coverage.xml
                python -m coverage html
                python -m coverage report
                ;;
            validate)
                openapi verificar
                python scripts/validar_bdd.py
                python -m pytest --junitxml=tmp/validation.xml "$@"
                ;;
        esac
        ;;
    *) printf 'Tarea interna desconocida: %s\n' "$task" >&2; exit 2 ;;
esac
