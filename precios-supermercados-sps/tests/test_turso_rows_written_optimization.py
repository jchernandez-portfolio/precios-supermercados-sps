"""La persistencia diaria no escribe en Turso las ofertas que no cambiaron.

Turso cobra también las filas de tablas TEMP: copiar el snapshot completo agotó la
cuota mensual el 2026-12-22. El resultado debe seguir siendo idéntico al de la
implementación SQLite de referencia.
"""
from __future__ import annotations

import random
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "tests")]

import actualizar_mvp_sqlite_la_colonia as sqlite_updater  # noqa: E402
import actualizar_mvp_turso_la_colonia as turso_updater  # noqa: E402
from test_actualizar_mvp_turso_la_colonia import (  # noqa: E402
    apply_remote_sql_locally,
    database,
    dump,
    product,
    snapshot,
)


def _rows_written(path: Path, raw: bytes, run_id: str) -> int:
    """Filas insertadas o cambiadas en la conexión, tablas TEMP incluidas."""
    snap = sqlite_updater.validate_snapshot_bytes(raw)
    con = sqlite3.connect(path, isolation_level=None)
    try:
        for _, sql, args in turso_updater._mutation_steps(
            turso_updater._normalised_json(snap), location_id=str(snap["location_id"]),
            observed_at=str(snap["observed_at_utc"]), run_id=run_id, sku_count=len(snap["products"]),
            catalog_count=len(snap["products"]), artifact_id=None, digest="d" * 64,
        ):
            con.execute(sql, args)
        return con.total_changes
    finally:
        con.close()


def test_unchanged_offers_cost_no_writes_regardless_of_catalog_size(tmp_path: Path) -> None:
    written = []
    for count in (20, 400):
        path = database(tmp_path / f"{count}.db")
        rows = [product(f"sku-{i}", f"product-{i}", f"item-{i}") for i in range(count)]
        apply_remote_sql_locally(path, snapshot("2026-12-01T01:00:00Z", rows), run_id="run-1")
        written.append(_rows_written(path, snapshot("2026-12-02T01:00:00Z", rows), "run-2"))
    assert written[0] == written[1] <= 10


def test_writes_follow_the_changed_offers(tmp_path: Path) -> None:
    path = database(tmp_path / "mvp.db")
    rows = [product(f"sku-{i}", f"product-{i}", f"item-{i}") for i in range(200)]
    apply_remote_sql_locally(path, snapshot("2026-12-01T01:00:00Z", rows), run_id="run-1")
    rows[7] = product("sku-7", "product-7", "item-7", price="90.00")
    # incoming, delta, cierre y apertura de una sola oferta, más corrida y guardas.
    assert _rows_written(path, snapshot("2026-12-02T01:00:00Z", rows), "run-2") <= 14


@pytest.mark.parametrize("seed", range(6))
def test_random_sequences_match_the_sqlite_reference(tmp_path: Path, seed: int) -> None:
    rng = random.Random(seed)
    reference, candidate = database(tmp_path / "reference.db"), database(tmp_path / "candidate.db")
    offers: dict[int, dict[str, object]] = {}
    for step in range(12):
        rows = []
        for index in rng.sample(range(12), rng.randint(6, 12)):  # ausencias y reapariciones
            if index not in offers or rng.random() < 0.2:  # la mayoría sigue igual
                offers[index] = product(
                    f"sku-{index}", f"product-{index}", f"item-{index}", price=rng.choice(["80.00", "90.00"]),
                    availability=rng.choice(["in_stock", "out_of_stock"]),
                ) | {"brand": rng.choice([None, "Marca", "MARCA"]), "ean": rng.choice([None, "7400000000001"])}
            rows.append(offers[index])
        raw = snapshot(f"2026-12-{step + 1:02d}T01:00:00Z", rows, rng.choice(["la_colonia_sps", "la_colonia_tgu"]))
        sqlite_updater.apply_snapshot(reference, raw, run_id=f"run-{step}", source_artifact_id="artifact")
        apply_remote_sql_locally(candidate, raw, run_id=f"run-{step}")
        assert dump(candidate) == dump(reference)
