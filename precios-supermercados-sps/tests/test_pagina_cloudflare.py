"""Copia de prueba de Súper Compras en Cloudflare: sólo archivos, sin buscadores ni bots."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGINA = ROOT / "edge" / "pagina"


def test_worker_only_serves_the_built_folder() -> None:
    config = json.loads((PAGINA / "wrangler.json").read_text(encoding="utf-8"))
    assert config["name"] == "super-compras-prueba"
    assert config["workers_dev"] is True and config["preview_urls"] is False
    assert config["assets"] == {"directory": "./sitio"}
    # Sin código ni accesos: las peticiones a archivos no gastan la cuota de Workers.
    assert not {"main", "vars", "routes", "route", "triggers", "r2_buckets", "kv_namespaces"} & set(config)


def test_test_copy_stays_out_of_search_engines() -> None:
    headers = (PAGINA / "publico" / "_headers").read_text(encoding="utf-8")
    assert headers.startswith("/*\n")
    assert "  X-Robots-Tag: noindex, nofollow, noarchive\n" in headers
    assert "  X-Content-Type-Options: nosniff\n" in headers
    robots = (PAGINA / "publico" / "robots.txt").read_text(encoding="utf-8")
    assert re.search(r"^User-agent: \*\nDisallow: /$", robots, re.MULTILINE)


def test_extra_files_never_replace_app_files() -> None:
    extra = {path.name for path in (PAGINA / "publico").iterdir()}
    app = {path.name for path in (ROOT / "super-compras").iterdir()}
    assert extra == {"_headers", "robots.txt"} and not extra & app


def test_wrangler_is_locked_with_hashes() -> None:
    package = json.loads((PAGINA / "package.json").read_text(encoding="utf-8"))
    lock = json.loads((PAGINA / "package-lock.json").read_text(encoding="utf-8"))
    version = package["devDependencies"]["wrangler"]
    assert re.fullmatch(r"\d+\.\d+\.\d+", version)
    assert lock["packages"]["node_modules/wrangler"]["version"] == version
    for name, item in lock["packages"].items():
        if name:
            assert item["resolved"].startswith("https://registry.npmjs.org/"), name
            assert item["integrity"].startswith("sha512-"), name
