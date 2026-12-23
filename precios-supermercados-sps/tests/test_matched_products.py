"""Tabla ``matched_products``: coincidencias no oficiales, siempre aparte de lo verificado."""
from __future__ import annotations

import base64
import gzip
import json
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import actualizar_mvp_turso_la_colonia as updater  # noqa: E402
import guardar_productos_verificados as cli  # noqa: E402
import verificar_integridad_turso as integrity  # noqa: E402
from precios_supermercados import matched_products as mp  # noqa: E402
from precios_supermercados import verified_products as vp  # noqa: E402
from precios_supermercados.product_master import SQLiteMasterStore  # noqa: E402
from test_verified_products import payload as verified_payload  # noqa: E402
from test_verified_products import row as verified_row  # noqa: E402

T1, T2 = "2027-01-01T06:00:00Z", "2027-01-02T06:00:00Z"
A, B = "00036000291452", "04006381333931"


def row(gtin: str = A, **changes: object) -> dict[str, object]:
    base: dict[str, object] = {
        "canonical_gtin": gtin, "brand": "Marca", "product_name": "Producto Marca", "net_content_value": "150",
        "net_content_unit": "g", "pack_count": 1, "category": "Alimentos", "store_count": 3, "community_size": "150 g",
        "community_url": "https://world.openfoodfacts.org/product/0036000291452", "matched_on": "2026-12-23",
    }
    return {**base, **changes}


def payload(*rows: dict[str, object], remove: tuple[str, ...] = ()) -> str:
    return json.dumps({"schema": mp.SCHEMA, "products": list(rows), "remove": list(remove)})


@pytest.fixture
def store() -> SQLiteMasterStore:
    return SQLiteMasterStore(sqlite3.connect(":memory:", isolation_level=None))


def codes(store: SQLiteMasterStore, table: str) -> list[str]:
    return [r[0] for r in store.connection.execute(f"SELECT canonical_gtin FROM {table} ORDER BY 1")]


def test_saves_in_its_own_table_and_repeating_writes_nothing(store: SQLiteMasterStore) -> None:
    vp.sync(store, vp.parse(verified_payload(verified_row(B))), now=T1, apply=True)
    official = store.connection.execute(f"SELECT * FROM {vp.TABLE_NAME}").fetchall()
    part = mp.parse(payload(row(A)))
    assert mp.sync(store, part, now=T1)["written"] is False
    result = mp.sync(store, part, now=T1, apply=True)
    assert (result["new"], result["already_official"], result["written"]) == (1, 0, True)
    assert codes(store, mp.TABLE_NAME) == [A]
    assert store.connection.execute(f"SELECT * FROM {vp.TABLE_NAME}").fetchall() == official
    changes = store.connection.total_changes
    assert mp.sync(store, part, now=T2, apply=True)["written"] is False
    assert store.connection.total_changes == changes


def test_an_official_code_never_enters(store: SQLiteMasterStore) -> None:
    vp.sync(store, vp.parse(verified_payload(verified_row(A))), now=T1, apply=True)
    result = mp.sync(store, mp.parse(payload(row(A), row(B))), now=T1, apply=True)
    assert (result["products"], result["new"], result["already_official"]) == (2, 1, 1)
    assert codes(store, mp.TABLE_NAME) == [B]


def test_a_code_that_became_official_leaves_and_stays_in_history(store: SQLiteMasterStore) -> None:
    part = mp.parse(payload(row(A), row(B)))
    mp.sync(store, part, now=T1, apply=True)
    vp.sync(store, vp.parse(verified_payload(verified_row(A))), now=T2, apply=True)
    result = mp.sync(store, part, now=T2, apply=True)
    assert (result["removed"], result["already_official"]) == (1, 1)
    assert codes(store, mp.TABLE_NAME) == [B]
    ((gtin, action, previous),) = store.connection.execute(
        f"SELECT canonical_gtin,action,previous_json FROM {mp.CHANGES_TABLE}"
    ).fetchall()
    assert (gtin, action, json.loads(previous)["store_count"]) == (A, "removed", 3)


def test_change_keeps_the_previous_value(store: SQLiteMasterStore) -> None:
    mp.sync(store, mp.parse(payload(row())), now=T1, apply=True)
    assert mp.sync(store, mp.parse(payload(row(net_content_value="155"))), now=T2, apply=True)["changed"] == 1
    ((previous,),) = store.connection.execute(f"SELECT previous_json FROM {mp.CHANGES_TABLE}").fetchall()
    assert json.loads(previous)["net_content_value"] == "150"


@pytest.mark.parametrize("bad", [
    {"store_count": 1}, {"store_count": True}, {"store_count": "3"},  # una sola tienda no es coincidencia
    {"community_size": " "}, {"community_url": "https://tienda.example/p"}, {"community_url": None},
    {"canonical_gtin": "00036000291453"}, {"brand": ""}, {"net_content_value": "0"}, {"net_content_unit": "unit"},
    {"pack_count": 0}, {"matched_on": "23/12/2026"}, {"source_kind": "brand_site"},
])
def test_incomplete_matches_never_enter(bad: dict[str, object]) -> None:
    with pytest.raises(vp.VerifiedProductsError):
        mp.parse(payload(row(**bad)))


@pytest.mark.parametrize("site", ["openfoodfacts", "openbeautyfacts", "openpetfoodfacts", "openproductsfacts"])
def test_only_the_open_facts_sites_count_as_community(site: str) -> None:
    assert mp.parse(payload(row(community_url=f"https://world.{site}.org/product/0036000291452"))).products
    with pytest.raises(vp.VerifiedProductsError):
        mp.parse(payload(row(community_url=f"https://world.{site}.org.example/product/0036000291452")))


def test_each_kind_of_data_is_refused_by_the_other_table() -> None:
    with pytest.raises(vp.VerifiedProductsError):
        vp.parse(payload(row()))
    with pytest.raises(vp.VerifiedProductsError):
        mp.parse(verified_payload(verified_row()))


def test_daily_guard_and_weekly_check_know_the_tables() -> None:
    for table in (mp.TABLE_NAME, mp.CHANGES_TABLE):
        assert table in updater.OPTIONAL_DERIVED_TABLES
        assert table in integrity.OPTIONAL_COUNTED_TABLES


def test_the_file_decides_the_table_and_only_counts_are_printed(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    database, event = tmp_path / "t.sqlite", tmp_path / "event.json"
    sqlite3.connect(database).close()
    for text in (verified_payload(verified_row(B)), payload(row(A)), json.dumps({"schema": "otro", "products": [], "remove": []})):
        event.write_text(json.dumps({"inputs": {"datos": base64.b64encode(gzip.compress(text.encode())).decode()}}))
        expected = 1 if '"otro"' in text else 0
        assert cli.main(["--sqlite", str(database), "--event", str(event), "--apply"]) == expected
    output = capsys.readouterr().out
    assert '"table": "verified_products"' in output and '"table": "matched_products"' in output
    assert A not in output and "Producto Marca" not in output  # el registro de Actions es público
    connection = sqlite3.connect(database)
    assert connection.execute(f"SELECT canonical_gtin FROM {vp.TABLE_NAME}").fetchall() == [(B,)]
    assert connection.execute(f"SELECT canonical_gtin FROM {mp.TABLE_NAME}").fetchall() == [(A,)]
