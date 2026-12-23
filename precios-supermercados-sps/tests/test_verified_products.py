"""Tabla ``verified_products``: sólo datos con fuente oficial, sólo cambios, con historial."""
from __future__ import annotations

import gzip
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import actualizar_mvp_turso_la_colonia as updater  # noqa: E402
import guardar_productos_verificados as cli  # noqa: E402
import verificar_integridad_turso as integrity  # noqa: E402
from precios_supermercados import verified_products as vp  # noqa: E402
from precios_supermercados.product_master import SQLiteMasterStore  # noqa: E402

T1, T2 = "2027-01-01T06:00:00Z", "2027-01-02T06:00:00Z"
A, B, C = "00036000291452", "04006381333931", "00012345678905"


def row(gtin: str = A, **changes: object) -> dict[str, object]:
    base: dict[str, object] = {
        "canonical_gtin": gtin, "brand": "Marca", "product_name": "Producto Marca", "net_content_value": "946.4",
        "net_content_unit": "ml", "pack_count": 1, "category": "Alimentos", "source_kind": "brand_site",
        "source_name": "Official Product", "source_size": "32 fl oz", "source_url": "https://marca.example/p",
        "verified_on": "2026-12-23",
    }
    return {**base, **changes}


def payload(*rows: dict[str, object]) -> str:
    return json.dumps({"schema": vp.SCHEMA, "products": list(rows)})


@pytest.fixture
def store() -> SQLiteMasterStore:
    return SQLiteMasterStore(sqlite3.connect(":memory:", isolation_level=None))


def saved(store: SQLiteMasterStore, table: str = vp.TABLE_NAME) -> list[tuple[object, ...]]:
    return store.connection.execute(f"SELECT * FROM {table} ORDER BY 1").fetchall()


def test_dry_run_reports_without_writing(store: SQLiteMasterStore) -> None:
    result = vp.sync(store, vp.parse(payload(row())), now=T1)
    assert (result["new"], result["written"]) == (1, False)
    assert store.connection.execute("SELECT count(*) FROM sqlite_master").fetchone() == (0,)


def test_same_file_twice_writes_nothing(store: SQLiteMasterStore) -> None:
    products = vp.parse(payload(row(A), row(B)))
    assert vp.sync(store, products, now=T1, apply=True)["new"] == 2
    before = saved(store)
    changes = store.connection.total_changes
    result = vp.sync(store, products, now=T2, apply=True)
    assert (result["new"], result["changed"], result["removed"], result["unchanged"], result["written"]) == (0, 0, 0, 2, False)
    assert store.connection.total_changes == changes and saved(store) == before


def test_change_updates_only_that_row_and_keeps_the_previous_value(store: SQLiteMasterStore) -> None:
    vp.sync(store, vp.parse(payload(row(A), row(B))), now=T1, apply=True)
    result = vp.sync(store, vp.parse(payload(row(A, net_content_value="1000"), row(B))), now=T2, apply=True)
    assert (result["changed"], result["unchanged"]) == (1, 1)
    now = dict(store.connection.execute(f"SELECT canonical_gtin,updated_at_utc FROM {vp.TABLE_NAME}").fetchall())
    assert now == {A: T2, B: T1}
    ((gtin, at, action, previous),) = saved(store, vp.CHANGES_TABLE)
    assert (gtin, at, action) == (A, T2, "changed")
    assert json.loads(str(previous))["net_content_value"] == "946.4"
    created = store.connection.execute(f"SELECT created_at_utc FROM {vp.TABLE_NAME} WHERE canonical_gtin=?", (A,))
    assert created.fetchone() == (T1,)


def test_missing_codes_are_refused_unless_allowed_and_then_kept_in_history(store: SQLiteMasterStore) -> None:
    vp.sync(store, vp.parse(payload(row(A), row(B))), now=T1, apply=True)
    only_a = vp.parse(payload(row(A)))
    refused = vp.sync(store, only_a, now=T2, apply=True)
    assert (refused["refused"], refused["written"]) == ("verified_products_would_remove_rows", False)
    assert len(saved(store)) == 2
    assert vp.sync(store, only_a, now=T2, apply=True, allow_removals=True)["removed"] == 1
    assert [r[0] for r in saved(store)] == [A]
    assert [(r[0], r[2]) for r in saved(store, vp.CHANGES_TABLE)] == [(B, "removed")]


def test_failure_leaves_everything_as_it_was(store: SQLiteMasterStore) -> None:
    vp.sync(store, vp.parse(payload(row(A))), now=T1, apply=True)
    store.connection.execute(f"CREATE TRIGGER stop BEFORE INSERT ON {vp.TABLE_NAME} BEGIN SELECT RAISE(ABORT,'x'); END")
    with pytest.raises(sqlite3.Error):
        vp.sync(store, vp.parse(payload(row(A, brand="Otra"), row(C))), now=T2, apply=True)
    assert [r[1] for r in saved(store)] == ["Marca"] and saved(store, vp.CHANGES_TABLE) == []


@pytest.mark.parametrize("bad", [
    {"canonical_gtin": "00036000291453"},  # dígito verificador malo
    {"canonical_gtin": "36000291452"},  # sin rellenar
    {"brand": " "}, {"product_name": ""}, {"category": ""},
    {"net_content_value": None}, {"net_content_value": "0"}, {"net_content_value": "NaN"},
    {"net_content_unit": "oz"}, {"pack_count": 0}, {"pack_count": True},
    {"source_kind": "community"},  # Open Food Facts orienta, no verifica
    {"source_kind": "store"}, {"source_url": "http://marca.example"}, {"source_url": ""},
    {"verified_on": "23/12/2026"}, {"extra": 1},
])
def test_uncertain_or_malformed_data_never_enters(bad: dict[str, object]) -> None:
    with pytest.raises(vp.VerifiedProductsError):
        vp.parse(payload(row(**bad)))


def test_repeated_or_empty_files_are_refused() -> None:
    for text in (payload(row(), row()), payload(), "{}", "x"):
        with pytest.raises(vp.VerifiedProductsError):
            vp.parse(text)


def test_daily_guard_and_weekly_check_know_the_tables() -> None:
    for table in (vp.TABLE_NAME, vp.CHANGES_TABLE):
        assert table in updater.OPTIONAL_DERIVED_TABLES
        assert table in integrity.OPTIONAL_COUNTED_TABLES


def test_cli_checks_the_file_hash_and_prints_only_counts(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source, database = tmp_path / "v.json.gz", tmp_path / "t.sqlite"
    source.write_bytes(gzip.compress(payload(row()).encode()))
    sqlite3.connect(database).close()
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    base = ["--sqlite", str(database), "--file", str(source), "--apply", "--sha256"]
    assert cli.main([*base, "0" * 64]) == 1
    assert cli.main([*base, digest]) == 0
    output = capsys.readouterr().out
    assert '"new": 1' in output
    assert A not in output and "Producto Marca" not in output  # el registro de Actions es público
    assert sqlite3.connect(database).execute(f"SELECT count(*) FROM {vp.TABLE_NAME}").fetchone() == (1,)
