#!/usr/bin/env python3
"""Aplica snapshots completos por supermercado a las cinco tablas Turso."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
if str(ROOT / "src") not in sys.path:
    sys.path.append(str(ROOT / "src"))

import turso_local  # noqa: E402
from actualizar_mvp_sqlite_la_colonia import (  # noqa: E402
    COLONIAL_LOCATIONS,
    LOCATIONS,
    PRICESMART_LOCATIONS,
    SUPERMARKET_ID,
    WALMART_LOCATIONS,
    SnapshotError,
    _minor,
    validate_snapshot_bytes,
)
from precios_supermercados import capture_membership  # noqa: E402
from precios_supermercados.unpriced_unavailable import (  # noqa: E402
    UNPRICED_OBSERVATIONS_INDEX_SQL,
    UNPRICED_OBSERVATIONS_TABLE_SQL,
)

EXPECTED_TABLES = {"supermarkets", "locations", "products", "price_history", "scrape_runs"}
# Tablas derivadas que la persistencia diaria tolera sin tocarlas: perfiles de
# homologación, producto maestro (docs/homologation/product-master-v1.md),
# observaciones de productos listados sin precio y no disponibles,
# especificaciones PriceSmart (las escribe sólo el workflow semanal) y decisiones
# de tamaño del panel de revisión (size_decisions; faltaba: el 12-nov la primera
# decisión guardada creó la tabla y el refresco falló con turso_schema_mismatch)
# con su evidencia de foto por oferta (size_offer_evidence, motor v2.10)
# y membresía de la última captura aceptada por contexto (capture_membership,
# ofertas no vistas; la crea esta persistencia sólo con el interruptor activo).
# También los productos con fuente oficial y su historial (verified_products,
# verified_product_changes) y las coincidencias no oficiales (matched_products,
# matched_product_changes); los escribe sólo scripts/guardar_productos_verificados.py.
OPTIONAL_DERIVED_TABLES = {
    "product_homologation_profiles",
    "master_products",
    "master_product_links",
    "master_link_rejections",
    "master_sync_state",
    "master_sync_dirty",
    "catalog_unpriced_observations",
    "pricesmart_product_specs",
    "size_decisions",
    "size_offer_evidence",
    "verified_products",
    "verified_product_changes",
    "matched_products",
    "matched_product_changes",
    capture_membership.TABLE_NAME,
}


def _validate_table_names(names: object) -> None:
    try:
        observed = {str(name) for name in names}
    except TypeError as exc:
        raise SnapshotError("turso_schema_mismatch") from exc
    if not EXPECTED_TABLES <= observed:
        raise SnapshotError("turso_schema_mismatch")
    if not observed <= EXPECTED_TABLES | OPTIONAL_DERIVED_TABLES:
        raise SnapshotError("turso_schema_mismatch")


def _http_url(value: str) -> str:
    url = value.strip().rstrip("/")
    if url.startswith("libsql://"):
        return "https://" + url.removeprefix("libsql://")
    if url.startswith("https://"):
        return url
    raise SnapshotError("turso_database_url_invalid")


def _value(value: object) -> dict[str, str]:
    if value is None:
        return {"type": "null"}
    if isinstance(value, bool):
        return {"type": "integer", "value": str(int(value))}
    if isinstance(value, int):
        return {"type": "integer", "value": str(value)}
    return {"type": "text", "value": str(value)}


def _stmt(sql: str, args: tuple[object, ...] = ()) -> dict[str, Any]:
    return {"sql": sql, "args": [_value(value) for value in args]}


def _pipeline(url: str, token: str, requests: list[dict[str, Any]]) -> dict[str, Any]:
    if url.startswith(turso_local.SCHEME):
        return turso_local.pipeline(url, requests)
    req = urllib.request.Request(
        _http_url(url) + "/v2/pipeline",
        data=json.dumps({"requests": requests}, separators=(",", ":")).encode(),
        headers={
            "Authorization": "Bearer " + token.strip(),
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            data = json.load(response)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")
        raise SnapshotError(f"turso_http_{exc.code}:{body[:300]}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise SnapshotError(f"turso_connection_failed:{exc}") from exc
    if not isinstance(data, dict):
        raise SnapshotError("turso_response_invalid")
    return data


def _scalar(value: object) -> object:
    if not isinstance(value, dict):
        return value
    if value.get("type") == "null":
        return None
    raw = value.get("value")
    return int(raw) if value.get("type") == "integer" and isinstance(raw, str) else raw


def _execute_rows(result: object) -> list[list[object]]:
    if not isinstance(result, dict) or result.get("type") != "ok":
        raise SnapshotError(f"turso_execute_failed:{result}")
    response = result.get("response")
    if not isinstance(response, dict) or response.get("type") != "execute":
        raise SnapshotError("turso_execute_response_invalid")
    query = response.get("result")
    if not isinstance(query, dict) or not isinstance(query.get("rows"), list):
        raise SnapshotError("turso_execute_result_invalid")
    return [[_scalar(value) for value in row] for row in query["rows"]]


def _normalised_json(snapshot: dict[str, Any]) -> str:
    rows = []
    for row in snapshot["products"]:
        rows.append({
            "source_key_type": str(row["source_key_type"]),
            "source_key": str(row["source_key"]),
            "source_catalog_product_id": str(row["product_id"]),
            "source_item_id": str(row["item_id"]),
            "reference": row["reference"],
            "ean": row["ean"],
            "name": row["source_name"],
            "brand": row["brand"],
            "presentation": row["presentation"],
            "category": row["category"],
            "current_price_minor": _minor(
                row["current_price"],
                snapshot["supermarket_id"] not in {"walmart", "pricesmart"},
            ),
            "reported_regular_price_minor": _minor(row["reported_regular_price"]),
            "is_promotion": None if row["is_promotion"] is None else int(row["is_promotion"]),
            "availability": row["availability"],
        })
    return json.dumps(rows, ensure_ascii=False, separators=(",", ":"))


def _normalised_unpriced_json(snapshot: dict[str, Any]) -> str | None:
    """Observaciones sin precio agotadas; ``None`` si el snapshot no declara la sección."""
    if "unpriced_unavailable" not in snapshot:
        return None
    rows = [
        {
            "source_key_type": str(entry["source_key_type"]),
            "source_key": str(entry["source_key"]),
            "source_catalog_product_id": str(entry["product_id"]),
            "name": entry["source_name"],
            "brand": entry["brand"],
            "category": entry["category"],
            "presentation": entry["presentation"],
            "ean": entry["ean"],
        }
        for entry in snapshot["unpriced_unavailable"]
    ]
    return json.dumps(rows, ensure_ascii=False, separators=(",", ":"))


def _unpriced_steps(
    unpriced_incoming: str,
    *,
    location_id: str,
    observed_at: str,
    supermarket_id: str,
) -> tuple[list[tuple[str, str, tuple[object, ...]]], list[tuple[str, str, tuple[object, ...]]]]:
    """Pasos (antes de BEGIN, antes de COMMIT) para SKU listados sin precio y agotados.

    Coste Turso acotado al alcance afectado: búsquedas por PK/índice para las pocas
    entradas sin precio (≤2 % del catálogo) y, para ``priced_since_utc``, sólo las
    observaciones pendientes del contexto vía índice parcial. Nunca crea
    ``products``/``price_history`` sin precio; si el producto tenía un periodo
    current con precio, ese periodo se cierra (deja de ser oferta comparable).
    """
    count = len(json.loads(unpriced_incoming))
    before_begin = [
        ("drop_unpriced_table", "DROP TABLE IF EXISTS temp.unpriced_incoming", ()),
        (
            "unpriced_table",
            """CREATE TEMP TABLE unpriced_incoming(
                source_key_type TEXT NOT NULL, source_key TEXT NOT NULL,
                source_catalog_product_id TEXT NOT NULL, name TEXT NOT NULL,
                brand TEXT, category TEXT, presentation TEXT, ean TEXT,
                UNIQUE(source_key_type, source_key)) STRICT""",
            (),
        ),
        (
            "unpriced_load",
            """INSERT INTO unpriced_incoming SELECT
                json_extract(value,'$.source_key_type'),json_extract(value,'$.source_key'),
                json_extract(value,'$.source_catalog_product_id'),json_extract(value,'$.name'),
                json_extract(value,'$.brand'),json_extract(value,'$.category'),
                json_extract(value,'$.presentation'),json_extract(value,'$.ean')
                FROM json_each(?)""",
            (unpriced_incoming,),
        ),
        (
            # Debe ir inmediatamente después de unpriced_load.
            "guard_unpriced_incoming",
            "INSERT INTO guard_ok SELECT CASE WHEN changes()=? THEN 0 ELSE 1 END",
            (count,),
        ),
    ]
    # CROSS JOIN fija el orden: recorre las pocas entradas sin precio y busca cada
    # producto por su UNIQUE(supermarket_id,source_key_type,source_key), en vez de
    # recorrer todos los productos del supermercado.
    unpriced_products = """SELECT p.product_id FROM unpriced_incoming AS u
                    CROSS JOIN products AS p ON p.supermarket_id=?
                     AND p.source_key_type=u.source_key_type AND p.source_key=u.source_key"""
    before_commit = [
        (
            "guard_unpriced_out_of_order",
            f"""INSERT INTO guard_ok SELECT CASE WHEN EXISTS(
                SELECT 1 FROM price_history
                WHERE location_id=? AND valid_to_utc IS NULL
                  AND product_id IN ({unpriced_products})
                  AND julianday(?)<=julianday(valid_from_utc)
                ) THEN 1 ELSE 0 END""",
            (location_id, supermarket_id, observed_at),
        ),
        (
            "close_unpriced_history",
            f"""UPDATE price_history SET valid_to_utc=?
                WHERE supermarket_id=? AND location_id=? AND valid_to_utc IS NULL
                  AND product_id IN ({unpriced_products})""",
            (observed_at, supermarket_id, location_id, supermarket_id),
        ),
        (
            "upsert_unpriced_observations",
            """INSERT INTO catalog_unpriced_observations(
                supermarket_id,location_id,source_key_type,source_key,
                source_catalog_product_id,name,brand,category,presentation,ean,
                first_seen_utc,last_seen_utc,priced_since_utc)
                SELECT ?,?,source_key_type,source_key,source_catalog_product_id,name,
                  brand,category,presentation,ean,?,?,NULL
                FROM unpriced_incoming WHERE 1
                ON CONFLICT(supermarket_id,location_id,source_key_type,source_key) DO UPDATE SET
                source_catalog_product_id=excluded.source_catalog_product_id,
                name=excluded.name,brand=excluded.brand,category=excluded.category,
                presentation=excluded.presentation,ean=excluded.ean,
                last_seen_utc=excluded.last_seen_utc,priced_since_utc=NULL
                WHERE julianday(excluded.last_seen_utc)>julianday(catalog_unpriced_observations.last_seen_utc)""",
            (supermarket_id, location_id, observed_at, observed_at),
        ),
        (
            "mark_unpriced_priced",
            """UPDATE catalog_unpriced_observations SET priced_since_utc=?
                WHERE supermarket_id=? AND location_id=? AND priced_since_utc IS NULL
                  AND julianday(last_seen_utc)<julianday(?)
                  AND EXISTS(SELECT 1 FROM incoming i
                    WHERE i.source_key_type=catalog_unpriced_observations.source_key_type
                      AND i.source_key=catalog_unpriced_observations.source_key
                      AND i.current_price_minor IS NOT NULL)""",
            (observed_at, supermarket_id, location_id, observed_at),
        ),
    ]
    return before_begin, before_commit


def _preflight(
    url: str, token: str, *, location_id: str, run_id: str, supermarket_id: str = SUPERMARKET_ID
) -> dict[str, object] | None:
    queries = [
        (
            "SELECT name FROM sqlite_master WHERE type='table' "
            "AND name NOT LIKE 'sqlite_%' ORDER BY name",
            (),
        ),
        (
            "SELECT supermarket_id, city_name FROM locations WHERE location_id=?",
            (location_id,),
        ),
        (
            "SELECT location_id, run_status, source_json_sha256 "
            "FROM scrape_runs WHERE scrape_run_id=?",
            (run_id,),
        ),
    ]
    if supermarket_id in {"walmart", "pricesmart"}:
        queries.append(("SELECT name,sql FROM sqlite_master WHERE name IN ('locations','price_history','idx_locations_city_legacy') ORDER BY name", ()))
    data = _pipeline(
        url,
        token,
        [{"type": "execute", "stmt": _stmt(sql, args)} for sql, args in queries]
        + [{"type": "close"}],
    )
    results = data.get("results")
    if not isinstance(results, list) or len(results) < 3:
        raise SnapshotError("turso_preflight_response_invalid")
    _validate_table_names(str(row[0]) for row in _execute_rows(results[0]))
    locations = {
        SUPERMARKET_ID: LOCATIONS, "colonial": COLONIAL_LOCATIONS,
        "walmart": WALMART_LOCATIONS, "pricesmart": PRICESMART_LOCATIONS,
    }[supermarket_id]
    if supermarket_id == "walmart":
        from migrar_mvp_walmart import schema_ready
        if len(results) < 4 or not schema_ready(_execute_rows(results[3])):
            raise SnapshotError("walmart_schema_migration_required")
    if supermarket_id == "pricesmart":
        from migrar_mvp_pricesmart import schema_ready
        if len(results) < 4 or not schema_ready(_execute_rows(results[3])):
            raise SnapshotError("pricesmart_schema_migration_required")
    found = _execute_rows(results[1])
    if found != [[supermarket_id, locations[location_id]]] and not (supermarket_id in {"colonial", "walmart", "pricesmart"} and not found):
        raise SnapshotError("turso_location_mismatch")
    rows = _execute_rows(results[2])
    if not rows:
        return None
    if len(rows) != 1:
        raise SnapshotError("turso_run_duplicate")
    return {"location_id": rows[0][0], "run_status": rows[0][1], "sha": rows[0][2]}


def _distinct_keys(incoming: str) -> int:
    """Llaves distintas del snapshot: una repetida o perdida hace fallar guard_incoming."""
    return len({(row["source_key_type"], row["source_key"]) for row in json.loads(incoming)})


_PRODUCT_FIELDS = (
    "source_catalog_product_id", "source_item_id", "reference", "ean",
    "name", "brand", "presentation", "category",
)
_PRICE_FIELDS = ("current_price_minor", "reported_regular_price_minor", "is_promotion", "availability")


def _incoming_load_sql(*, pending_unpriced: bool) -> str:
    """Carga en incoming sólo lo nuevo o distinto a lo guardado (args: JSON, súper, súper, ubicación).

    ``pending_unpriced`` conserva además las ofertas con una observación sin precio
    pendiente de cerrar (paso mark_unpriced_priced), aunque no hayan cambiado.
    """
    columns = ",".join(
        f"CAST(json_extract(value,'$.{field}') AS INTEGER) AS {field}"
        if field in {"current_price_minor", "reported_regular_price_minor", "is_promotion"}
        else f"json_extract(value,'$.{field}') AS {field}"
        for field in ("source_key_type", "source_key", *_PRODUCT_FIELDS, *_PRICE_FIELDS)
    )
    different = " OR ".join([
        "p.product_id IS NULL", "ph.product_id IS NULL",
        *(f"p.{field} IS NOT i.{field}" for field in _PRODUCT_FIELDS),
        *(f"ph.{field} IS NOT i.{field}" for field in _PRICE_FIELDS),
    ])
    if pending_unpriced:
        different += """ OR EXISTS(SELECT 1 FROM catalog_unpriced_observations o
            WHERE o.supermarket_id=p.supermarket_id AND o.location_id=ph.location_id
              AND o.source_key_type=i.source_key_type AND o.source_key=i.source_key
              AND o.priced_since_utc IS NULL)"""
    return f"""INSERT INTO incoming
        SELECT i.* FROM (SELECT {columns} FROM json_each(?)) i
        LEFT JOIN products p ON p.supermarket_id=?
         AND p.source_key_type=i.source_key_type AND p.source_key=i.source_key
        LEFT JOIN price_history ph ON ph.product_id=p.product_id
         AND ph.supermarket_id=? AND ph.location_id=? AND ph.valid_to_utc IS NULL
        WHERE {different}"""


def _mutation_steps(
    incoming: str,
    *,
    location_id: str,
    observed_at: str,
    run_id: str,
    sku_count: int,
    catalog_count: int,
    artifact_id: str | None,
    digest: str,
    supermarket_id: str = SUPERMARKET_ID,
    unpriced_incoming: str | None = None,
    membership_keys: list[str] | None = None,
) -> list[tuple[str, str, tuple[object, ...]]]:
    # Optimización Turso (rows written): Turso cobra también lo que se escribe en
    # tablas TEMP y sus índices. Copiar el snapshot completo costaba 3 filas por
    # oferta sin cambios (≈ 340 mil por corrida) y el 2026-12-22 agotó los 10 M
    # mensuales. Por eso incoming recibe sólo las ofertas nuevas o con alguna
    # diferencia; lo que ya está igual no se escribe en ningún lado.
    #
    # Optimización Turso (rows read): las guardas no releen el snapshot completo
    # (las llaves recibidas se cuentan antes de enviar) y la verificación
    # final sólo busca en price_history los productos que cambiaron: los demás
    # conservan el periodo current ya comparado en incoming_load, porque close_history
    # sólo toca `changed=1` dentro de la misma transacción.
    steps = [
        # Turso puede reutilizar la misma sesión Hrana aun después de `close`.
        # Limpiar staging residual evita que una segunda ubicación falle por
        # nombres TEMP conservados por esa sesión.
        ("drop_incoming_table", "DROP TABLE IF EXISTS temp.incoming", ()),
        ("drop_guard_table", "DROP TABLE IF EXISTS temp.guard_ok", ()),
        ("drop_delta_table", "DROP TABLE IF EXISTS temp.delta", ()),
        (
            "incoming_table",
            """CREATE TEMP TABLE incoming(
                source_key_type TEXT NOT NULL, source_key TEXT NOT NULL,
                source_catalog_product_id TEXT NOT NULL, source_item_id TEXT NOT NULL,
                reference TEXT, ean TEXT, name TEXT NOT NULL, brand TEXT,
                presentation TEXT, category TEXT, current_price_minor INTEGER,
                reported_regular_price_minor INTEGER, is_promotion INTEGER,
                availability TEXT NOT NULL,
                UNIQUE(source_key_type, source_key)) STRICT""",
            (),
        ),
        (
            "guard_table",
            "CREATE TEMP TABLE guard_ok(value INTEGER NOT NULL CHECK(value=0)) STRICT",
            (),
        ),
        (
            "guard_incoming",
            "INSERT INTO guard_ok SELECT CASE WHEN ?=? THEN 0 ELSE 1 END",
            (_distinct_keys(incoming), sku_count),
        ),
        ("begin", "BEGIN IMMEDIATE", ()),
        (
            "guard_existing_duplicates",
            """INSERT INTO guard_ok SELECT CASE WHEN EXISTS(
                SELECT 1 FROM price_history
                WHERE supermarket_id=? AND location_id=? AND valid_to_utc IS NULL
                GROUP BY product_id HAVING COUNT(*)>1) THEN 1 ELSE 0 END""",
            (supermarket_id, location_id),
        ),
        (
            "incoming_load",
            _incoming_load_sql(pending_unpriced=unpriced_incoming is not None),
            (incoming, supermarket_id, supermarket_id, location_id),
        ),
        (
            "upsert_products",
            """INSERT INTO products(
                supermarket_id,source_key_type,source_key,source_catalog_product_id,
                source_item_id,reference,ean,name,brand,presentation,category)
                SELECT ?,source_key_type,source_key,source_catalog_product_id,
                source_item_id,reference,ean,name,brand,presentation,category
                FROM incoming WHERE 1
                ON CONFLICT(supermarket_id,source_key_type,source_key) DO UPDATE SET
                source_catalog_product_id=excluded.source_catalog_product_id,
                source_item_id=excluded.source_item_id,reference=excluded.reference,
                ean=excluded.ean,name=excluded.name,brand=excluded.brand,
                presentation=excluded.presentation,category=excluded.category
                WHERE products.source_catalog_product_id IS NOT excluded.source_catalog_product_id
                   OR products.source_item_id IS NOT excluded.source_item_id
                   OR products.reference IS NOT excluded.reference
                   OR products.ean IS NOT excluded.ean
                   OR products.name IS NOT excluded.name
                   OR products.brand IS NOT excluded.brand
                   OR products.presentation IS NOT excluded.presentation
                   OR products.category IS NOT excluded.category""",
            (supermarket_id,),
        ),
        (
            "delta_table",
            """CREATE TEMP TABLE delta(
                product_id INTEGER PRIMARY KEY,
                had_current INTEGER NOT NULL CHECK(had_current IN (0,1)),
                changed INTEGER NOT NULL CHECK(changed IN (0,1)),
                previous_valid_from_utc TEXT,
                current_price_minor INTEGER,
                reported_regular_price_minor INTEGER,
                is_promotion INTEGER,
                availability TEXT NOT NULL) STRICT""",
            (),
        ),
        (
            "delta_load",
            """INSERT INTO delta
                SELECT p.product_id,
                  CASE WHEN ph.product_id IS NULL THEN 0 ELSE 1 END,
                  CASE WHEN ph.product_id IS NULL
                    OR ph.current_price_minor IS NOT i.current_price_minor
                    OR ph.reported_regular_price_minor IS NOT i.reported_regular_price_minor
                    OR ph.is_promotion IS NOT i.is_promotion
                    OR ph.availability IS NOT i.availability
                    THEN 1 ELSE 0 END,
                  ph.valid_from_utc,
                  i.current_price_minor,i.reported_regular_price_minor,
                  i.is_promotion,i.availability
                FROM incoming i
                JOIN products p ON p.supermarket_id=?
                 AND p.source_key_type=i.source_key_type AND p.source_key=i.source_key
                LEFT JOIN price_history ph ON ph.product_id=p.product_id
                 AND ph.supermarket_id=? AND ph.location_id=? AND ph.valid_to_utc IS NULL""",
            (supermarket_id, supermarket_id, location_id),
        ),
        (
            # Debe ir inmediatamente después de delta_load.
            "guard_delta",
            "INSERT INTO guard_ok SELECT CASE WHEN changes()=(SELECT COUNT(*) FROM incoming) THEN 0 ELSE 1 END",
            (),
        ),
        (
            "guard_out_of_order",
            """INSERT INTO guard_ok SELECT CASE WHEN EXISTS(
                SELECT 1 FROM delta
                WHERE changed=1 AND had_current=1
                  AND julianday(?)<=julianday(previous_valid_from_utc)
                ) THEN 1 ELSE 0 END""",
            (observed_at,),
        ),
        (
            "insert_run",
            """INSERT INTO scrape_runs(
                scrape_run_id,supermarket_id,location_id,observed_at_utc,run_status,
                sku_count,catalog_product_count,source_artifact_id,source_json_sha256,error_reason)
                VALUES(?,?,?,?,'success',?,?,?,?,NULL)""",
            (
                run_id,
                supermarket_id,
                location_id,
                observed_at,
                sku_count,
                catalog_count,
                artifact_id,
                digest,
            ),
        ),
        (
            "close_history",
            """UPDATE price_history AS ph SET valid_to_utc=?
                WHERE ph.supermarket_id=? AND ph.location_id=? AND ph.valid_to_utc IS NULL
                  AND ph.product_id IN (
                    SELECT product_id FROM delta WHERE changed=1 AND had_current=1
                  )""",
            (observed_at, supermarket_id, location_id),
        ),
        (
            "open_history",
            """INSERT INTO price_history(
                product_id,supermarket_id,location_id,current_price_minor,
                reported_regular_price_minor,is_promotion,availability,currency,
                valid_from_utc,valid_to_utc,scrape_run_id)
                SELECT product_id,?,?,current_price_minor,reported_regular_price_minor,
                  is_promotion,availability,'HNL',?,NULL,?
                FROM delta WHERE changed=1""",
            (supermarket_id, location_id, observed_at, run_id),
        ),
        (
            "guard_current",
            """INSERT INTO guard_ok SELECT CASE WHEN EXISTS(
                SELECT 1 FROM delta d
                LEFT JOIN price_history ph ON ph.product_id=d.product_id
                 AND ph.supermarket_id=? AND ph.location_id=? AND ph.valid_to_utc IS NULL
                WHERE d.changed=1 AND (
                   ph.product_id IS NULL
                   OR ph.current_price_minor IS NOT d.current_price_minor
                   OR ph.reported_regular_price_minor IS NOT d.reported_regular_price_minor
                   OR ph.is_promotion IS NOT d.is_promotion
                   OR ph.availability IS NOT d.availability)
                ) THEN 1 ELSE 0 END""",
            (supermarket_id, location_id),
        ),
        (
            "guard_run",
            """INSERT INTO guard_ok SELECT CASE WHEN COUNT(*)=1 THEN 0 ELSE 1 END
                FROM scrape_runs WHERE scrape_run_id=?""",
            (run_id,),
        ),
        ("commit", "COMMIT", ()),
    ]

    if supermarket_id in {"colonial", "walmart", "pricesmart"}:
        name = {
            "colonial": "Supermercados Colonial",
            "walmart": "Walmart Honduras",
            "pricesmart": "PriceSmart Honduras",
        }[supermarket_id]
        city = {
            "colonial": COLONIAL_LOCATIONS,
            "walmart": WALMART_LOCATIONS,
            "pricesmart": PRICESMART_LOCATIONS,
        }[supermarket_id][location_id]
        begin = next(i for i, step in enumerate(steps) if step[0] == "begin")
        steps[begin + 1:begin + 1] = [
            ("register_supermarket", "INSERT OR IGNORE INTO supermarkets VALUES(?,?,'HN')", (supermarket_id, name)),
            ("register_location", "INSERT OR IGNORE INTO locations VALUES(?,?,?,'HN')", (location_id, supermarket_id, city)),
            ("guard_registered_scope", """INSERT INTO guard_ok SELECT CASE WHEN COUNT(*)=1 THEN 0 ELSE 1 END
                FROM locations l JOIN supermarkets s ON s.supermarket_id=l.supermarket_id
                WHERE l.location_id=? AND l.supermarket_id=?
                  AND l.city_name=? AND l.country_code='HN'
                  AND s.name=? AND s.country_code='HN'""", (location_id, supermarket_id, city, name)),
        ]
    if unpriced_incoming is not None:
        before_begin, before_commit = _unpriced_steps(
            unpriced_incoming,
            location_id=location_id,
            observed_at=observed_at,
            supermarket_id=supermarket_id,
        )
        begin = next(i for i, step in enumerate(steps) if step[0] == "begin")
        steps[begin:begin] = before_begin
        # incoming_load consulta las observaciones pendientes: la tabla va antes.
        load = next(i for i, step in enumerate(steps) if step[0] == "incoming_load")
        steps[load:load] = [
            ("unpriced_observations_table", UNPRICED_OBSERVATIONS_TABLE_SQL, ()),
            ("unpriced_observations_index", UNPRICED_OBSERVATIONS_INDEX_SQL, ()),
        ]
        commit = next(i for i, step in enumerate(steps) if step[0] == "commit")
        steps[commit:commit] = before_commit
    if membership_keys is not None:
        # Ofertas no vistas: 1 fila por contexto en la misma transacción que el
        # scrape_runs aceptado (sin lecturas por producto). Sólo con el interruptor.
        commit = next(i for i, step in enumerate(steps) if step[0] == "commit")
        steps[commit:commit] = capture_membership.persistence_steps(
            membership_keys,
            supermarket_id=supermarket_id,
            location_id=location_id,
            run_id=run_id,
            observed_at=observed_at,
        )
    return steps


def membership_keys_if_enabled(snapshot: dict[str, Any]) -> list[str] | None:
    """Llaves del snapshot aceptado si ``record_capture_membership`` está activo."""
    if not capture_membership.load_policy().record_capture_membership:
        return None
    return capture_membership.snapshot_keys(snapshot)


def membership_summary(keys: list[str] | None) -> dict[str, object]:
    return {} if keys is None else {"capture_membership_keys": len(set(keys))}


def _batch_request(steps: list[tuple[str, str, tuple[object, ...]]]) -> dict[str, Any]:
    begin = next(i for i, step in enumerate(steps) if step[0] == "begin")
    batch = []
    for index, (_, sql, args) in enumerate(steps):
        item: dict[str, Any] = {"stmt": _stmt(sql, args)}
        if index:
            item["condition"] = {"type": "ok", "step": index - 1}
        batch.append(item)
    batch.append({
        "condition": {
            "type": "or",
            "conds": [
                {"type": "error", "step": index}
                for index in range(begin + 1, len(steps))
            ],
        },
        "stmt": _stmt("ROLLBACK"),
    })
    return {"type": "batch", "batch": {"steps": batch}}


def _slots(value: object, size: int) -> list[object | None]:
    if isinstance(value, list):
        return [value[i] if i < len(value) else None for i in range(size)]
    if isinstance(value, dict):
        return [value.get(str(i)) for i in range(size)]
    raise SnapshotError("turso_batch_result_invalid")


def _run_batch(
    url: str, token: str, steps: list[tuple[str, str, tuple[object, ...]]]
) -> list[dict[str, Any] | None]:
    data = _pipeline(url, token, [_batch_request(steps), {"type": "close"}])
    results = data.get("results")
    if not isinstance(results, list) or not results or not isinstance(results[0], dict):
        raise SnapshotError("turso_batch_response_invalid")
    first = results[0]
    if first.get("type") != "ok":
        raise SnapshotError(f"turso_batch_failed:{first}")
    response = first.get("response")
    if not isinstance(response, dict) or response.get("type") != "batch":
        raise SnapshotError("turso_batch_response_invalid")
    result = response.get("result")
    if not isinstance(result, dict):
        raise SnapshotError("turso_batch_result_invalid")
    size = len(steps) + 1
    values = _slots(result.get("step_results"), size)
    errors = _slots(result.get("step_errors"), size)
    for index, error in enumerate(errors[:-1]):
        if error is None:
            continue
        name = steps[index][0]
        if name == "guard_out_of_order":
            raise SnapshotError("snapshot_out_of_order")
        if name.startswith("guard_"):
            raise SnapshotError(f"turso_invariant_failed:{name}")
        raise SnapshotError(f"turso_mutation_failed:{name}:{error}")
    if errors[-1] is not None:
        raise SnapshotError(f"turso_rollback_failed:{errors[-1]}")
    commit = next(i for i, step in enumerate(steps) if step[0] == "commit")
    if values[commit] is None:
        raise SnapshotError("turso_commit_missing")
    return [item if isinstance(item, dict) else None for item in values[:-1]]


def _affected(
    results: list[dict[str, Any] | None],
    steps: list[tuple[str, str, tuple[object, ...]]],
    name: str,
) -> int:
    index = next(i for i, step in enumerate(steps) if step[0] == name)
    result = results[index]
    if not isinstance(result, dict) or not isinstance(result.get("affected_row_count"), int):
        raise SnapshotError(f"turso_affected_count_invalid:{name}")
    return int(result["affected_row_count"])


def persist_snapshot(
    raw: bytes,
    *,
    database_url: str,
    auth_token: str,
    run_id: str,
    source_artifact_id: str | None = None,
    supermarket_id: str = SUPERMARKET_ID,
) -> dict[str, object]:
    snapshot = validate_snapshot_bytes(raw, supermarket_id=supermarket_id)
    if not run_id.strip():
        raise SnapshotError("run_id_missing")
    if not auth_token.strip():
        raise SnapshotError("turso_auth_token_missing")
    digest = hashlib.sha256(raw).hexdigest()
    location_id = str(snapshot["location_id"])
    previous = _preflight(
        database_url, auth_token, location_id=location_id, run_id=run_id, supermarket_id=supermarket_id
    )
    if previous is not None:
        if (
            previous["location_id"] == location_id
            and previous["run_status"] == "success"
            and previous["sha"] == digest
        ):
            return {
                "run_id": run_id,
                "location_id": location_id,
                "source_json_sha256": digest,
                "replayed": True,
                "products_processed": 0,
                "history_opened": 0,
                "history_closed": 0,
                "history_unchanged": 0,
            }
        raise SnapshotError("run_id_conflict")

    unpriced_incoming = _normalised_unpriced_json(snapshot)
    membership_keys = membership_keys_if_enabled(snapshot)
    steps = _mutation_steps(
        _normalised_json(snapshot),
        location_id=location_id,
        observed_at=str(snapshot["observed_at_utc"]),
        run_id=run_id,
        sku_count=len(snapshot["products"]),
        catalog_count=int(snapshot["catalog_products_reported"]),
        artifact_id=source_artifact_id,
        digest=digest,
        supermarket_id=supermarket_id,
        unpriced_incoming=unpriced_incoming,
        membership_keys=membership_keys,
    )
    results = _run_batch(database_url, auth_token, steps)
    opened = _affected(results, steps, "open_history")
    # Las claves sin precio sólo aparecen cuando el snapshot declara la sección:
    # los resúmenes de snapshots anteriores (evidencia congelada) no cambian.
    unpriced_summary = {} if unpriced_incoming is None else {
        "unpriced_unavailable": len(snapshot["unpriced_unavailable"]),
        "history_closed_unpriced": _affected(results, steps, "close_unpriced_history"),
    }
    return {
        "run_id": run_id,
        "location_id": location_id,
        "source_json_sha256": digest,
        "replayed": False,
        "products_processed": len(snapshot["products"]),
        "history_opened": opened,
        "history_closed": _affected(results, steps, "close_history"),
        "history_unchanged": len(snapshot["products"]) - opened,
        **unpriced_summary,
        **membership_summary(membership_keys),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("snapshot_json", type=Path)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--supermarket", choices=(SUPERMARKET_ID, "colonial", "walmart", "pricesmart"), default=SUPERMARKET_ID)
    parser.add_argument("--source-artifact-id")
    args = parser.parse_args()
    url = os.environ.get("TURSO_DATABASE_URL", "")
    token = os.environ.get("TURSO_AUTH_TOKEN", "")
    if not url.strip() or not token.strip():
        raise SystemExit("TURSO_DATABASE_URL/TURSO_AUTH_TOKEN missing")
    try:
        summary = persist_snapshot(
            args.snapshot_json.read_bytes(),
            database_url=url,
            auth_token=token,
            run_id=args.run_id,
            source_artifact_id=args.source_artifact_id,
            supermarket_id=args.supermarket,
        )
    except SnapshotError as exc:
        raise SystemExit(str(exc)) from exc
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
