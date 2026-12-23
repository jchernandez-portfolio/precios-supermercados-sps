#!/usr/bin/env python3
"""Guarda en ``verified_products`` los productos con fuente oficial.

Por defecto sólo compara (no escribe); ``--apply`` guarda lo que cambió. El archivo
(JSON, o JSON comprimido con gzip) es privado: su huella SHA-256 se exige para saber
que es el aprobado y en pantalla sólo salen cantidades.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import sqlite3
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

from precios_supermercados.product_master import SQLiteMasterStore  # noqa: E402
from precios_supermercados.verified_products import VerifiedProductsError, parse, sync  # noqa: E402


def _load(path: Path, digest: str) -> str:
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != digest.strip().lower():
        raise VerifiedProductsError("verified_products_sha256_mismatch")
    try:
        return (gzip.decompress(content) if content[:2] == b"\x1f\x8b" else content).decode("utf-8")
    except (OSError, EOFError, UnicodeDecodeError) as error:
        raise VerifiedProductsError("verified_products_file_unreadable") from error


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--sqlite", type=Path)
    target.add_argument("--turso", action="store_true")
    parser.add_argument("--file", type=Path, required=True)
    parser.add_argument("--sha256", required=True, help="huella del archivo aprobado")
    parser.add_argument("--apply", action="store_true", help="escribe (por defecto sólo compara)")
    parser.add_argument("--allow-removals", action="store_true", help="permite quitar códigos que ya no vienen")
    args = parser.parse_args(argv)
    now = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    options = {"now": now, "apply": args.apply, "allow_removals": args.allow_removals}
    try:
        products = parse(_load(args.file, args.sha256))
        if args.sqlite is not None:
            if not args.sqlite.is_file():
                raise SystemExit("sqlite_file_missing")
            connection = sqlite3.connect(args.sqlite, isolation_level=None)
            try:
                result = sync(SQLiteMasterStore(connection), products, **options)
            finally:
                connection.close()
        else:
            from backfill_homologacion_turso import TursoMasterStore  # noqa: PLC0415

            url, token = os.environ.get("TURSO_DATABASE_URL", ""), os.environ.get("TURSO_AUTH_TOKEN", "")
            if not url.strip() or not token.strip():
                raise SystemExit("turso_credentials_missing")
            result = sync(TursoMasterStore(url, token), products, **options)
    except VerifiedProductsError as error:
        result = {"refused": str(error), "written": False}
    print(json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True))
    return 1 if result.get("refused") else 0


if __name__ == "__main__":
    raise SystemExit(main())
