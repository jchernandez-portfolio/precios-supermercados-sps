"""Copia de prueba de Súper Compras en Cloudflare: sólo archivos, sin buscadores ni bots."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import armar_pagina_cloudflare as armar  # noqa: E402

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


# ------------------------------------------------------------------ datos y fotos dentro del sitio
def _datos(root: Path) -> Path:
    """Catálogo mínimo de las dos ciudades con sus huellas."""
    for ciudad, foto in ((root, 3), (root / "cities" / "tegucigalpa", "a1b2c3d4e5")):
        ciudad.mkdir(parents=True, exist_ok=True)
        search = json.dumps({"columns": ["id", "photo"], "rows": [["abc123", foto], ["sinfoto", 0]]}).encode()
        (ciudad / "search.json").write_bytes(search)
        (ciudad / "manifest.json").write_text(json.dumps({
            "schema": "rpi-consumer-catalog-manifest/v3", "search_file": "search.json",
            "files": [{"path": "search.json", "sha256": hashlib.sha256(search).hexdigest(), "bytes": len(search)}],
        }), encoding="utf-8")
    (root / "cities.json").write_text(json.dumps({"cities": [
        {"slug": "san-pedro-sula", "manifest": "manifest.json"},
        {"slug": "tegucigalpa", "manifest": "cities/tegucigalpa/manifest.json"}]}), encoding="utf-8")
    return root


def _fotos(root: Path) -> Path:
    (root / "ab").mkdir(parents=True)
    (root / "ab" / "abc123.webp").write_bytes(b"RIFF0000WEBPx")
    (root / "ab" / "abnousada.webp").write_bytes(b"RIFF0000WEBPx")
    return root


def _armar(tmp_path: Path) -> Path:
    salida = tmp_path / "sitio"
    armar.armar(ROOT / "super-compras", PAGINA / "publico", _datos(tmp_path / "v3"), _fotos(tmp_path / "img"), salida)
    return salida


def test_el_sitio_lleva_los_precios_y_las_fotos_que_faltaban(tmp_path: Path) -> None:
    salida = _armar(tmp_path)
    assert '<body data-catalog-url="./datos/manifest.json">' in (salida / "index.html").read_text(encoding="utf-8")
    assert (salida / "datos" / "cities" / "tegucigalpa" / "search.json").is_file()
    # Sólo las fotos v1 que usa el catálogo; las v2 ya viven en R2.
    assert [p.name for p in (salida / "fotos").rglob("*.webp")] == ["abc123.webp"]
    assert 'export const PHOTO_BASE = "./fotos/";' in (salida / "data.js").read_text(encoding="utf-8")
    assert (salida / "_headers").is_file() and (salida / "robots.txt").is_file()


def test_la_copia_no_puede_cargar_fotos_de_github(tmp_path: Path) -> None:
    csp = re.search(r'Content-Security-Policy" content="([^"]+)"', (_armar(tmp_path) / "index.html").read_text(encoding="utf-8")).group(1)
    reglas = {parte.split()[0]: parte.split()[1:] for parte in csp.split(";") if parte.strip()}
    assert not any("github" in origen for origen in reglas["img-src"])
    # El panel de revisión del dueño sigue usando GitHub hasta el último paso de la mudanza.
    assert "https://api.github.com" in reglas["connect-src"]


def test_un_archivo_alterado_o_ausente_no_se_publica(tmp_path: Path) -> None:
    datos = _datos(tmp_path / "v3")
    (datos / "cities" / "tegucigalpa" / "search.json").write_text("{}", encoding="utf-8")
    with pytest.raises(armar.ArmadoError, match="huella_distinta:cities/tegucigalpa/search.json"):
        armar.armar(ROOT / "super-compras", PAGINA / "publico", datos, _fotos(tmp_path / "img"), tmp_path / "s")
    (datos / "cities" / "tegucigalpa" / "search.json").unlink()
    with pytest.raises(armar.ArmadoError, match="falta:cities/tegucigalpa/search.json"):
        armar.armar(ROOT / "super-compras", PAGINA / "publico", datos, _fotos(tmp_path / "img2"), tmp_path / "s2")


def test_respeta_los_limites_del_plan_gratis(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(armar, "MAX_ARCHIVOS", 5)
    with pytest.raises(armar.ArmadoError, match="demasiados_archivos"):
        _armar(tmp_path)
    monkeypatch.setattr(armar, "MAX_ARCHIVOS", 20_000)
    monkeypatch.setattr(armar, "MAX_BYTES", 10)
    with pytest.raises(armar.ArmadoError, match="archivo_muy_grande"):
        armar.armar(ROOT / "super-compras", PAGINA / "publico", tmp_path / "v3", tmp_path / "img", tmp_path / "otro")
