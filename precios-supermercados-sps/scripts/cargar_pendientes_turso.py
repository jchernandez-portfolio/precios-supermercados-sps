#!/usr/bin/env python3
"""Carga en Turso, en orden, los días que no se pudieron guardar.

Corre dentro del corte diario, antes de guardar el día: así el historial nunca se
salta una fecha ni se carga al revés. Cada captura usa el mismo código de siempre y
repetirla no cambia nada. Si Turso sigue bloqueado o no responde, se detiene con
error, el corte de hoy tampoco se guarda y queda como un pendiente más.
"""

from __future__ import annotations

import argparse
import json
import os
import tempfile
import time
from collections.abc import Callable
from pathlib import Path

import actualizar_mvp_turso_comisariato_los_andes as los_andes
import actualizar_mvp_turso_paiz as paiz
from actualizar_mvp_sqlite_la_colonia import SnapshotError, validate_snapshot_bytes
from ensamblar_adquisicion_diaria import AssemblyError, assemble
from preparar_copia_local import (
    CAPTURAS,
    INTENTOS,
    CopiaError,
    corridas,
    descargar,
    guardar_captura,
    pendientes,
)

# Rechazos propios de una captura: repetirlos daría siempre lo mismo.
RECHAZOS = frozenset({"snapshot_out_of_order", "run_id_conflict"})


class CargaDetenida(RuntimeError):
    """Turso no aceptó la escritura; ``resultado`` trae lo que sí se guardó."""

    def __init__(self, motivo: str, resultado: list[dict[str, str]]) -> None:
        super().__init__(motivo)
        self.resultado = resultado


def anteriores(runs: list[dict], actual: int) -> list[int]:
    """Pendientes previos a la corrida actual (los ids de GitHub crecen con el tiempo)."""
    return pendientes([run for run in runs if int(run["id"]) < actual])


def _validar(cadena: str, raw: bytes) -> None:
    if cadena == "los_andes":
        los_andes.validate_snapshot_bytes(raw)
    elif cadena == "paiz":
        paiz.validate_snapshot_bytes(raw)
    else:
        validate_snapshot_bytes(raw, supermarket_id=cadena)


def _guardar(url: str, token: str, cadena: str, raw: bytes, clave: str) -> str:
    """Omite sólo una captura inválida o fuera de orden; cualquier otro error detiene la cola."""
    try:
        _validar(cadena, raw)
    except SnapshotError as exc:
        return f"omitida:{exc}"[:200]
    for intento in range(1, INTENTOS + 1):
        try:
            return guardar_captura(url, token, cadena, raw, clave)
        except SnapshotError as exc:
            motivo = str(exc)
            if motivo in RECHAZOS or motivo.startswith("turso_invariant_failed:"):
                return f"omitida:{motivo}"[:200]
            if "BLOCKED" in motivo or not motivo.startswith("turso_") or intento == INTENTOS:
                raise
            time.sleep(10 * intento)
    raise AssertionError("inalcanzable")


def cargar(url: str, token: str, cola: list[int], bajar: Callable[[int, Path], None]) -> list[dict[str, str]]:
    resultado: list[dict[str, str]] = []
    for run_id in cola:
        with tempfile.TemporaryDirectory() as carpeta:
            handoffs, trabajo = Path(carpeta) / "handoffs", Path(carpeta) / "trabajo"
            try:
                bajar(run_id, handoffs)
                cadenas = assemble(handoffs, trabajo, run_id=str(run_id), allow_missing=True)["retailers"]
            except AssemblyError as exc:
                resultado.append({"captura": str(run_id), "estado": f"omitida:{exc}"})
                continue
            except CopiaError as exc:
                raise CargaDetenida(str(exc), resultado) from exc
            for cadena, relativo, sufijo in CAPTURAS:
                if cadena not in cadenas:  # type: ignore[operator]
                    continue
                clave = f"{run_id}-{sufijo}"
                try:
                    estado = _guardar(url, token, cadena, (trabajo / relativo).read_bytes(), clave)
                except SnapshotError as exc:
                    raise CargaDetenida(f"{clave}:{exc}"[:300], resultado) from exc
                resultado.append({"captura": clave, "estado": estado})
    return resultado


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidencia", type=Path, required=True)
    args = parser.parse_args()
    repo, actual = os.environ["GITHUB_REPOSITORY"], int(os.environ["GITHUB_RUN_ID"])
    url, token = os.environ.get("TURSO_DATABASE_URL", ""), os.environ.get("TURSO_AUTH_TOKEN", "")
    if not url.strip() or not token.strip():
        raise SystemExit("TURSO_DATABASE_URL/TURSO_AUTH_TOKEN missing")
    cola = anteriores(corridas(repo), actual)
    evidencia: dict[str, object] = {"pendientes": cola, "capturas": [], "detenida": None}
    try:
        evidencia["capturas"] = cargar(url, token, cola, lambda run_id, destino: descargar(repo, run_id, destino))
    except CargaDetenida as exc:
        evidencia["capturas"], evidencia["detenida"] = exc.resultado, str(exc)
    args.evidencia.parent.mkdir(parents=True, exist_ok=True)
    args.evidencia.write_text(json.dumps(evidencia, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(evidencia, ensure_ascii=False, sort_keys=True))
    for item in evidencia["capturas"]:  # type: ignore[attr-defined]
        if item["estado"].startswith("omitida"):
            print(f"::warning title=Captura pendiente omitida::{item['captura']} {item['estado']}")
    if evidencia["detenida"]:
        print(f"::error title=Turso no aceptó los días pendientes::{len(cola)} corridas siguen en espera; la de hoy se suma")
        raise SystemExit(1)
    if cola:
        print(f"::notice title=Días pendientes cargados::{len(cola)} corridas quedaron en Turso")


if __name__ == "__main__":
    main()
