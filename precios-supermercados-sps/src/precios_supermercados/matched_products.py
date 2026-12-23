"""Productos que coinciden en tres fuentes no oficiales (``matched_products``).

Dos o más tiendas, el archivo maestro del dueño y Open Food Facts (o sus sitios hermanos) dicen el mismo
contenido para el mismo código. **No es dato oficial**: vive en su propia tabla y nunca
se mezcla con ``verified_products``. Si un código ya es oficial no entra, y si estaba
sale (queda en el historial). Quien lea ambas tablas debe preferir la oficial.
"""
from __future__ import annotations

import re
from collections.abc import Mapping

from . import verified_products as base
from .product_master import MasterStore

SCHEMA = "rpi-matched-products/v1"
TABLE_NAME = "matched_products"
CHANGES_TABLE = "matched_product_changes"
MIN_STORES = 2
FIELDS = (
    "canonical_gtin", "brand", "product_name", "net_content_value", "net_content_unit", "pack_count", "category",
    "store_count", "community_size", "community_url", "matched_on",
)
TABLE_SQL = f"""CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
  canonical_gtin TEXT PRIMARY KEY CHECK(length(canonical_gtin)=14),
  brand TEXT NOT NULL, product_name TEXT NOT NULL,
  net_content_value TEXT NOT NULL, net_content_unit TEXT NOT NULL CHECK(net_content_unit IN ('g','ml')),
  pack_count INTEGER NOT NULL CHECK(pack_count>=1), category TEXT NOT NULL,
  store_count INTEGER NOT NULL CHECK(store_count>={MIN_STORES}),
  community_size TEXT NOT NULL, community_url TEXT NOT NULL, matched_on TEXT NOT NULL,
  row_hash TEXT NOT NULL, created_at_utc TEXT NOT NULL, updated_at_utc TEXT NOT NULL
) WITHOUT ROWID"""


def _check(item: Mapping[str, object], fail: base.Fail) -> None:
    stores = item["store_count"]
    if type(stores) is not int or stores < MIN_STORES:
        raise fail("store_count")
    url = item["community_url"]
    if not isinstance(url, str) or not re.fullmatch(r"https://world\.open(?:food|beauty|petfood|products)facts\.org/product/\d{8,14}", url):
        raise fail("community_url")


MATCHED = base.Contract(
    SCHEMA, TABLE_NAME, CHANGES_TABLE, FIELDS, TABLE_SQL,
    ("brand", "product_name", "category", "community_size"), ("g", "ml"), "matched_on", _check,
)


def parse(text: str) -> base.Part:
    return base.parse(text, MATCHED)


def sync(store: MasterStore, part: base.Part, *, now: str, apply: bool = False) -> dict[str, object]:
    """Como la tabla oficial, pero deja fuera (y saca) lo que ya tiene fuente oficial."""
    official = base.stored_hashes(store, base.TABLE_NAME)
    products = tuple(product for product in part.products if product["canonical_gtin"] not in official)
    kept = base.Part(products, tuple({*part.remove, *map(str, official)}), part.contract)
    result = base.sync(store, kept, now=now, apply=apply)
    return {**result, "products": len(part.products), "already_official": len(part.products) - len(products)}
