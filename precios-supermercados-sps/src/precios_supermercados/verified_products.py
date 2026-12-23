"""Productos con fuente oficial, uno por código de barras (``verified_products``).

Sólo entra lo comprobado: la página de la marca o una base de gobierno muestra
juntos el código, el producto y el contenido. Lo que está por confirmar no se
guarda. Se comparan huellas y se escriben únicamente las filas que cambiaron; el
valor anterior queda en ``verified_product_changes``. Los datos de entrada son
privados: nunca se versionan ni se imprimen. Pueden venir en partes: una parte sólo
toca los códigos que nombra y quitar uno exige pedirlo en ``remove``. Ver ``docs/homologation/tabla-maestra-v1.md``.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation

from .identifiers import canonicalize_gtin
from .product_master import MasterStore

SCHEMA = "rpi-verified-products/v1"
TABLE_NAME = "verified_products"
CHANGES_TABLE = "verified_product_changes"
UNITS = ("g", "ml", "unit")
# Open Food Facts es de la comunidad y las tiendas no son fuente: no existen aquí.
SOURCE_KINDS = ("brand_site", "usda", "government")
CHUNK = 500
MAX_PRODUCTS = 100_000

_REQUIRED_TEXT = ("brand", "product_name", "category", "source_name")
FIELDS = (
    "canonical_gtin", "brand", "product_name", "net_content_value", "net_content_unit", "pack_count", "category",
    "source_kind", "source_name", "source_size", "source_url", "verified_on",
)
TABLE_SQL = f"""CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
  canonical_gtin TEXT PRIMARY KEY CHECK(length(canonical_gtin)=14),
  brand TEXT NOT NULL, product_name TEXT NOT NULL,
  net_content_value TEXT NOT NULL, net_content_unit TEXT NOT NULL CHECK(net_content_unit IN ('g','ml','unit')),
  pack_count INTEGER NOT NULL CHECK(pack_count>=1), category TEXT NOT NULL,
  source_kind TEXT NOT NULL CHECK(source_kind IN ('brand_site','usda','government')),
  source_name TEXT NOT NULL, source_size TEXT NOT NULL, source_url TEXT NOT NULL, verified_on TEXT NOT NULL,
  row_hash TEXT NOT NULL, created_at_utc TEXT NOT NULL, updated_at_utc TEXT NOT NULL
) WITHOUT ROWID"""


def changes_sql(table: str) -> str:
    return f"""CREATE TABLE IF NOT EXISTS {table} (
  canonical_gtin TEXT NOT NULL, changed_at_utc TEXT NOT NULL,
  action TEXT NOT NULL CHECK(action IN ('changed','removed')), previous_json TEXT NOT NULL,
  PRIMARY KEY(canonical_gtin, changed_at_utc)
) WITHOUT ROWID"""


_KEYS = "(SELECT value FROM json_each(?))"
_VALUE_RE = re.compile(r"\d{1,9}(?:\.\d{1,3})?")

Product = dict[str, object]


Fail = Callable[[str], "VerifiedProductsError"]


@dataclass(frozen=True, slots=True)
class Contract:
    """Una tabla por código de barras: su formato, sus columnas y su revisión propia."""

    schema: str
    table: str
    changes_table: str
    fields: tuple[str, ...]
    table_sql: str
    text_fields: tuple[str, ...]
    units: tuple[str, ...]
    date_field: str
    check: Callable[[Mapping[str, object], Fail], None]

    @property
    def history_sql(self) -> str:
        previous = "json_object(" + ",".join(f"'{name}',{name}" for name in self.fields) + ")"
        return (
            f"INSERT INTO {self.changes_table}(canonical_gtin,changed_at_utc,action,previous_json) "
            f"SELECT canonical_gtin,?,?,{previous} FROM {self.table} WHERE canonical_gtin IN {_KEYS}"
        )

    @property
    def delete_sql(self) -> str:
        return f"DELETE FROM {self.table} WHERE canonical_gtin IN {_KEYS}"

    @property
    def upsert_sql(self) -> str:
        stored = (*self.fields, "row_hash")
        return (
            f"INSERT INTO {self.table}({','.join(stored)},created_at_utc,updated_at_utc) SELECT "
            + ",".join(f"json_extract(value,'$.{name}')" for name in stored)
            + ",?,? FROM json_each(?) WHERE true ON CONFLICT(canonical_gtin) DO UPDATE SET "
            + ",".join(f"{name}=excluded.{name}" for name in (*stored[1:], "updated_at_utc"))
        )


@dataclass(frozen=True, slots=True)
class Part:
    products: tuple[Product, ...]
    remove: tuple[str, ...]
    contract: Contract


class VerifiedProductsError(ValueError):
    """Los datos no cumplen el contrato; nada se guarda."""


def _text(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _check_official(item: Mapping[str, object], fail: Fail) -> None:
    if item["source_kind"] not in SOURCE_KINDS:
        raise fail("source_kind")
    if not isinstance(item["source_size"], str):
        raise fail("source_size")
    url = item["source_url"]
    if not isinstance(url, str) or not re.fullmatch(r"https://[^\s/]+\S*", url):
        raise fail("source_url")


VERIFIED = Contract(
    SCHEMA, TABLE_NAME, CHANGES_TABLE, FIELDS, TABLE_SQL, _REQUIRED_TEXT, UNITS, "verified_on", _check_official
)


def _product(item: object, position: int, contract: Contract) -> Product:
    def fail(reason: str) -> VerifiedProductsError:
        # Sin el código ni el nombre: el registro de Actions es público.
        return VerifiedProductsError(f"verified_product_invalid:{position}:{reason}")

    if not isinstance(item, Mapping) or set(item) != set(contract.fields):
        raise fail("fields")
    gtin = item["canonical_gtin"]
    if not isinstance(gtin, str) or canonicalize_gtin(gtin) != gtin:
        raise fail("canonical_gtin")
    for name in contract.text_fields:
        value = item[name]
        if not isinstance(value, str) or not value.strip() or value != value.strip():
            raise fail(name)
    value = item["net_content_value"]
    try:
        positive = isinstance(value, str) and _VALUE_RE.fullmatch(value) is not None and Decimal(value) > 0
    except InvalidOperation:  # pragma: no cover - la expresión ya lo impide
        positive = False
    if not positive:
        raise fail("net_content_value")
    if item["net_content_unit"] not in contract.units:
        raise fail("net_content_unit")
    pack = item["pack_count"]
    if type(pack) is not int or pack < 1:
        raise fail("pack_count")
    contract.check(item, fail)
    try:
        day = item[contract.date_field]
        if not isinstance(day, str) or date.fromisoformat(day).isoformat() != day:
            raise ValueError
    except ValueError as error:
        raise fail(contract.date_field) from error
    product = {name: item[name] for name in contract.fields}
    product["row_hash"] = hashlib.sha256(_text(product).encode()).hexdigest()
    return product


def parse(text: str, contract: Contract = VERIFIED) -> Part:
    try:
        document = json.loads(text)
    except ValueError as error:
        raise VerifiedProductsError("verified_products_json_invalid") from error
    if not isinstance(document, dict) or set(document) != {"schema", "products", "remove"}:
        raise VerifiedProductsError("verified_products_schema_invalid")
    items, remove = document["products"], document["remove"]
    if document["schema"] != contract.schema or not isinstance(items, list) or not isinstance(remove, list):
        raise VerifiedProductsError("verified_products_schema_invalid")
    if not 0 < len(items) + len(remove) <= MAX_PRODUCTS:
        raise VerifiedProductsError("verified_products_count_invalid")
    products = tuple(_product(item, position, contract) for position, item in enumerate(items))
    if any(not isinstance(gtin, str) or canonicalize_gtin(gtin) != gtin for gtin in remove):
        raise VerifiedProductsError("verified_products_remove_invalid")
    if len({product["canonical_gtin"] for product in products} | set(remove)) != len(items) + len(remove):
        raise VerifiedProductsError("verified_products_repeated_gtin")
    return Part(products, tuple(remove), contract)


def _chunks(values: Sequence[object]) -> list[Sequence[object]]:
    return [values[start : start + CHUNK] for start in range(0, len(values), CHUNK)]


def stored_hashes(store: MasterStore, table: str) -> dict[str, object]:
    exists = store.query("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,))
    return dict(store.query(f"SELECT canonical_gtin,row_hash FROM {table}")) if exists else {}


def sync(store: MasterStore, part: Part, *, now: str, apply: bool = False) -> dict[str, object]:
    """Aplica una parte escribiendo sólo lo distinto.

    Cada lote de hasta 500 filas es una transacción; si uno falla, repetir la
    corrida continúa donde quedó, porque lo ya guardado sale igual.
    """
    products, contract = part.products, part.contract
    current = stored_hashes(store, contract.table)
    new = [product for product in products if product["canonical_gtin"] not in current]
    changed = [
        product for product in products
        if product["canonical_gtin"] in current and current[product["canonical_gtin"]] != product["row_hash"]
    ]
    removed = sorted(set(current) & set(part.remove))
    result: dict[str, object] = {
        "table": contract.table, "products": len(products), "new": len(new), "changed": len(changed), "removed": len(removed),
        "unchanged": len(products) - len(new) - len(changed), "dry_run": not apply, "written": False,
    }
    if not apply or not (new or changed or removed):
        return result
    history, upsert, delete = contract.history_sql, contract.upsert_sql, contract.delete_sql
    batches: list[list[tuple[str, str, tuple[object, ...]]]] = []
    for chunk in _chunks([*new, *changed]):
        before = _text([product["canonical_gtin"] for product in chunk if product["canonical_gtin"] in current])
        batches.append([("history", history, (now, "changed", before)), ("upsert", upsert, (now, now, _text(chunk)))])
    for chunk in _chunks(removed):
        batches.append([("history", history, (now, "removed", _text(chunk))), ("delete", delete, (_text(chunk),))])
    for index, steps in enumerate(batches):
        schema = [("create_table", contract.table_sql, ()), ("create_changes", changes_sql(contract.changes_table), ())] if index == 0 else []
        store.write([("begin", "BEGIN IMMEDIATE", ()), *schema, *steps, ("commit", "COMMIT", ())])
    return {**result, "written": True}
