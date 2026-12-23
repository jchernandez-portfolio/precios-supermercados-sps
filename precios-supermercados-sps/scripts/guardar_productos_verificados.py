#!/usr/bin/env python3
"""Guarda en ``verified_products`` los productos con fuente oficial.

Por defecto sólo compara (no escribe); ``--apply`` guarda lo que cambió. Los datos son
privados y el repositorio es público: llegan como entrada ``datos`` (JSON con gzip y
base64) de la corrida manual y se leen del archivo del evento, no de una variable de
entorno, porque Actions imprime las variables. En pantalla sólo salen cantidades.
"""
from __future__ import annotations

import argparse
import base64
import gzip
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


def _load(event: Path) -> str:
    document = json.loads(event.read_text(encoding="utf-8"))
    data = (document.get("inputs") or {}).get("datos") or ""
    try:
        return gzip.decompress(base64.b64decode(data, validate=True)).decode("utf-8")
    except (ValueError, OSError, EOFError) as error:
        raise VerifiedProductsError("verified_products_input_unreadable") from error


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--sqlite", type=Path)
    target.add_argument("--turso", action="store_true")
    parser.add_argument("--event", type=Path, required=True, help="archivo del evento (GITHUB_EVENT_PATH)")
    parser.add_argument("--apply", action="store_true", help="escribe (por defecto sólo compara)")
    args = parser.parse_args(argv)
    now = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        part = parse(_load(args.event))
        if args.sqlite is not None:
            if not args.sqlite.is_file():
                raise SystemExit("sqlite_file_missing")
            connection = sqlite3.connect(args.sqlite, isolation_level=None)
            try:
                result = sync(SQLiteMasterStore(connection), part, now=now, apply=args.apply)
            finally:
                connection.close()
        else:
            from backfill_homologacion_turso import TursoMasterStore  # noqa: PLC0415

            url, token = os.environ.get("TURSO_DATABASE_URL", ""), os.environ.get("TURSO_AUTH_TOKEN", "")
            if not url.strip() or not token.strip():
                raise SystemExit("turso_credentials_missing")
            result = sync(TursoMasterStore(url, token), part, now=now, apply=args.apply)
    except VerifiedProductsError as error:
        result = {"refused": str(error), "written": False}
    print(json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True))
    return 1 if result.get("refused") else 0


if __name__ == "__main__":
    raise SystemExit(main())
