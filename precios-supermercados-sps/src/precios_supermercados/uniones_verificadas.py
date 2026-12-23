"""Uniones por código de barras verificadas con datos oficiales y aprobadas por el dueño.

Dos súper pueden vender el mismo código y rotularlo distinto ("Yellow mustard 14oz"
contra "Mostaza Clásica 14 Oz"): el motor no lo puede saber por el texto y los deja en
tarjetas separadas. ``config/homologation/uniones-verificadas-v1.json`` lista los
códigos cuyo producto y contenido confirma una fuente oficial (USDA FoodData Central, la
página del fabricante con ese código o la lista de un gobierno estatal de EE. UU.) y que el
dueño aprobó. El contenido va en g, ml o unidades (``unit``: pañales, rasuradoras, bolsitas
de té).

La aprobación cubre exactamente lo revisado: código + súper + nombre publicado. Si un
súper cambia el nombre, esa oferta vuelve a las reglas normales. Módulo puro (sin red).
"""
from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path

from .identifiers import canonicalize_gtin
from .product_homologation import ProductProfile, fold_text
from .size_decisions import EVIDENCE_STORES, SizeDecision, SizeDecisionError

SCHEMA = "rpi-uniones-verificadas/v1"
DEFAULT_PATH = Path(__file__).resolve().parents[2] / "config" / "homologation" / "uniones-verificadas-v1.json"
_FIELDS = {"gtin", "marca", "producto", "valor", "unidad", "fuente", "ofertas"}


class UnionVerificadaError(ValueError):
    """El registro no cumple el contrato."""


@dataclass(frozen=True, slots=True)
class UnionVerificada:
    decision: SizeDecision  # contenido oficial
    ofertas: frozenset[tuple[str, str]]  # (súper, nombre normalizado) revisados

    def cubre(self, member: ProductProfile) -> bool:
        return (member.record.supermarket_id, fold_text(member.record.source_name) or "") in self.ofertas

    def ids(self, members: Iterable[ProductProfile]) -> frozenset[str]:
        return frozenset(member.record.source_record_id for member in members if self.cubre(member))


def _union(row: object, author: str, approved_at: str) -> UnionVerificada:
    if not isinstance(row, Mapping) or set(row) != _FIELDS:
        raise UnionVerificadaError("union_campos_invalidos")
    gtin = str(row["gtin"])
    if row["unidad"] not in {"g", "ml", "unit"} or not str(row["fuente"]).startswith("https://"):
        raise UnionVerificadaError(f"union_dato_oficial_invalido:{gtin}")
    offers = row["ofertas"]
    if not isinstance(offers, Mapping) or len(offers) < 2 or not set(offers) <= set(EVIDENCE_STORES) \
            or not all(isinstance(name, str) and fold_text(name) for name in offers.values()):
        raise UnionVerificadaError(f"union_ofertas_invalidas:{gtin}")
    try:
        decision = SizeDecision(
            canonical_gtin=gtin, decision="size", net_content_value=Decimal(str(row["valor"])),
            net_content_unit=str(row["unidad"]), decided_by=author, decided_at_utc=approved_at,
        )
    except (InvalidOperation, SizeDecisionError) as error:
        raise UnionVerificadaError(f"union_dato_oficial_invalido:{gtin}") from error
    return UnionVerificada(decision, frozenset((store, fold_text(name) or "") for store, name in offers.items()))


def leer_uniones(path: Path) -> dict[str, UnionVerificada]:
    """Registro → GTIN-14 → unión. Falla cerrado ante cualquier dato raro."""
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise UnionVerificadaError("uniones_ilegibles") from error
    if not isinstance(document, Mapping) or document.get("schema") != SCHEMA \
            or not isinstance(document.get("uniones"), list):
        raise UnionVerificadaError("uniones_esquema_invalido")
    author, approved_at = str(document.get("aprobado_por") or ""), str(document.get("aprobado_utc") or "")
    if not author or not approved_at:
        raise UnionVerificadaError("uniones_sin_aprobacion")
    result: dict[str, UnionVerificada] = {}
    for row in document["uniones"]:
        union = _union(row, author, approved_at)
        gtin = canonicalize_gtin(union.decision.canonical_gtin)
        if gtin is None or gtin in result:
            raise UnionVerificadaError(f"union_codigo_invalido_o_repetido:{gtin}")
        result[gtin] = union
    return result


@lru_cache(maxsize=1)
def uniones_vigentes() -> dict[str, UnionVerificada]:
    return leer_uniones(DEFAULT_PATH)
