"""Valida que JMeter haya recibido respuestas correctas en el escenario base."""

import csv
import math
import sys
from pathlib import Path


def main() -> int:
    report = Path(sys.argv[1])
    with report.open(encoding="utf-8", newline="") as file:
        samples = list(csv.DictReader(file))

    if len(samples) < 50:
        print(f"Se esperaban al menos 50 muestras; JMeter registró {len(samples)}.", file=sys.stderr)
        return 1

    failures = [
        sample
        for sample in samples
        if sample.get("success", "").lower() != "true" or sample.get("responseCode") != "200"
    ]
    if failures:
        for sample in failures[:10]:
            print(
                f"Fallo JMeter: HTTP {sample.get('responseCode')} "
                f"{sample.get('responseMessage')} ({sample.get('label')})",
                file=sys.stderr,
            )
        print(f"{len(failures)} de {len(samples)} muestras fallaron.", file=sys.stderr)
        return 1

    elapsed = sorted(int(sample["elapsed"]) for sample in samples)
    p95 = elapsed[math.ceil(len(elapsed) * 0.95) - 1]
    average = sum(elapsed) / len(elapsed)
    print(f"JMeter: {len(samples)} solicitudes correctas; promedio {average:.0f} ms; p95 {p95} ms.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
