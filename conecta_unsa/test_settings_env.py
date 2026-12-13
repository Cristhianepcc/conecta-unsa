import os
import subprocess
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(("ssl_redirect", "expected"), [(None, "True"), ("False", "False")])
def test_ssl_redirect_defaults_secure_but_can_be_disabled_for_internal_ci(ssl_redirect, expected):
    env = os.environ.copy()
    env.update(
        DEBUG="False",
        DJANGO_SETTINGS_MODULE="conecta_unsa.settings",
        PYTHON_DOTENV_DISABLED="1",
    )
    if ssl_redirect is None:
        env.pop("SECURE_SSL_REDIRECT", None)
    else:
        env["SECURE_SSL_REDIRECT"] = ssl_redirect

    result = subprocess.run(
        [sys.executable, "-c", "from django.conf import settings; print(settings.SECURE_SSL_REDIRECT)"],
        cwd=ROOT,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )

    assert result.stdout.strip() == expected
