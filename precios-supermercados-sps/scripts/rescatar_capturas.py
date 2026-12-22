#!/usr/bin/env python3
"""Reúne las capturas diarias que todavía existen antes de que GitHub las borre.

Baja los catálogos aceptados de cada corrida (sin las respuestas crudas) y
escribe un índice con SHA-256. Sólo lee GitHub; no usa Turso ni supermercados.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from collections.abc import Callable
from pathlib import Path

from preparar_copia_local import WORKFLOW, _gh, descargar


def rescatar(repo: str, salida: Path, desde: str, gh: Callable[[str], bytes] = _gh) -> dict:
    ruta = f"repos/{repo}/actions/workflows/{WORKFLOW}/runs?branch=main&status=completed&per_page=100&created=%3E%3D{desde}"
    corridas = []
    for run in sorted(json.loads(gh(ruta))["workflow_runs"], key=lambda item: item["created_at"]):
        destino = salida / f"{run['created_at'][:10]}-{run['id']}"
        with tempfile.TemporaryDirectory(dir=salida) as carpeta:
            descargar(repo, run["id"], Path(carpeta) / "h", gh)
            (Path(carpeta) / "h").rename(destino)
        corridas.append({
            "run_id": run["id"],
            "created_at": run["created_at"],
            "archivos": [
                {"archivo": str(path.relative_to(salida)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
                for path in sorted(destino.rglob("*.json"))
            ],
        })
    return {"schema": "precios-sps-capturas-rescatadas/v1", "desde": desde, "corridas": corridas}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--desde", required=True, help="AAAA-MM-DD")
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)
    indice = rescatar(os.environ["GITHUB_REPOSITORY"], args.salida, args.desde)
    (args.salida / "indice.json").write_text(json.dumps(indice, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for run in indice["corridas"]:
        print(run["created_at"], run["run_id"], len(run["archivos"]))
    if not any(run["archivos"] for run in indice["corridas"]):
        raise SystemExit("rescate_vacio")


if __name__ == "__main__":
    main()
