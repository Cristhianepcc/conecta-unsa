import csv
import subprocess
import sys
from pathlib import Path


VERIFIER = Path(__file__).resolve().parents[1] / "scripts" / "verify_jmeter.py"


def ejecutar_verificador(tmp_path, samples):
    report = tmp_path / "jmeter.jtl"
    with report.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["elapsed", "success", "responseCode", "responseMessage", "label"],
        )
        writer.writeheader()
        writer.writerows(samples)
    return subprocess.run(
        [sys.executable, str(VERIFIER), str(report)],
        capture_output=True,
        text=True,
        check=False,
    )


def muestra(response_code="200", success="true"):
    return {
        "elapsed": "120",
        "success": success,
        "responseCode": response_code,
        "responseMessage": "OK",
        "label": "GET inicio API",
    }


def test_acepta_cincuenta_respuestas_correctas(tmp_path):
    result = ejecutar_verificador(tmp_path, [muestra() for _ in range(50)])

    assert result.returncode == 0
    assert "50 solicitudes correctas" in result.stdout


def test_rechaza_menos_de_cincuenta_muestras(tmp_path):
    result = ejecutar_verificador(tmp_path, [muestra() for _ in range(49)])

    assert result.returncode == 1
    assert "al menos 50 muestras" in result.stderr


def test_rechaza_respuestas_http_fallidas(tmp_path):
    samples = [muestra() for _ in range(50)]
    samples[0] = muestra(response_code="500", success="false")
    result = ejecutar_verificador(tmp_path, samples)

    assert result.returncode == 1
    assert "HTTP 500" in result.stderr
