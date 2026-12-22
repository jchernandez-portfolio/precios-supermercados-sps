"""Responde el protocolo de Turso (Hrana v2) desde un archivo SQLite local.

``_pipeline`` lo usa cuando la dirección empieza con ``local-sqlite:``. Así la
persistencia, la homologación y las exportaciones corren sin cambios sobre una
copia temporal de Turso (``preparar_copia_local.py``), sin red ni credenciales.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from actualizar_mvp_sqlite_la_colonia import SnapshotError

SCHEME = "local-sqlite:"


def _entrada(value: dict[str, Any]) -> object:
    kind = value["type"]
    if kind == "null":
        return None
    return int(value["value"]) if kind == "integer" else value["value"]


def _salida(value: object) -> dict[str, Any]:
    if value is None:
        return {"type": "null"}
    if isinstance(value, int):
        return {"type": "integer", "value": str(value)}
    if isinstance(value, float):
        return {"type": "float", "value": value}
    if isinstance(value, str):
        return {"type": "text", "value": value}
    raise SnapshotError("turso_local_value_invalid")


def _ejecutar(con: sqlite3.Connection, stmt: dict[str, Any]) -> dict[str, Any]:
    antes = con.total_changes
    cursor = con.execute(stmt["sql"], [_entrada(value) for value in stmt.get("args", ())])
    rows = [[_salida(value) for value in row] for row in cursor.fetchall()]
    return {
        "cols": [{"name": col[0]} for col in cursor.description or ()],
        "rows": rows,
        "affected_row_count": con.total_changes - antes,
    }


def _cumple(cond: dict[str, Any] | None, results: list[Any], errors: list[Any]) -> bool:
    if cond is None:
        return True
    kind = cond["type"]
    if kind == "ok":
        return results[cond["step"]] is not None
    if kind == "error":
        return errors[cond["step"]] is not None
    if kind == "or":
        return any(_cumple(item, results, errors) for item in cond["conds"])
    raise SnapshotError(f"turso_local_condition_invalid:{kind}")


def _lote(con: sqlite3.Connection, steps: list[dict[str, Any]]) -> dict[str, Any]:
    results: list[Any] = []
    errors: list[Any] = []
    for step in steps:
        result = error = None
        if _cumple(step.get("condition"), results, errors):
            try:
                result = _ejecutar(con, step["stmt"])
            except sqlite3.Error as exc:
                error = {"message": str(exc), "code": "SQLITE_ERROR"}
        results.append(result)
        errors.append(error)
    return {"step_results": results, "step_errors": errors}


def _responder(con: sqlite3.Connection, request: dict[str, Any]) -> dict[str, Any]:
    kind = request["type"]
    if kind == "close":
        return {"type": "ok", "response": {"type": "close"}}
    if kind == "batch":
        return {"type": "ok", "response": {"type": "batch", "result": _lote(con, request["batch"]["steps"])}}
    if kind != "execute":
        raise SnapshotError(f"turso_local_request_invalid:{kind}")
    try:
        return {"type": "ok", "response": {"type": "execute", "result": _ejecutar(con, request["stmt"])}}
    except sqlite3.Error as exc:
        return {"type": "error", "error": {"message": str(exc), "code": "SQLITE_ERROR"}}


def pipeline(url: str, requests: list[dict[str, Any]]) -> dict[str, Any]:
    path = Path(url.removeprefix(SCHEME))
    if not path.is_file():
        raise SnapshotError("turso_local_missing")
    # Una conexión por petición, como Turso sin baton: las tablas TEMP no
    # sobreviven entre peticiones y una transacción sin COMMIT se descarta.
    con = sqlite3.connect(path, isolation_level=None)
    try:
        con.execute("PRAGMA foreign_keys=ON")
        con.execute("PRAGMA synchronous=OFF")
        return {"results": [_responder(con, request) for request in requests]}
    finally:
        con.close()
