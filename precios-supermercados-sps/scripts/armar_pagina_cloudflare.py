#!/usr/bin/env python3
"""Arma el sitio completo de Súper Compras para Cloudflare: app, precios y fotos v1.

La copia no necesita que el repositorio sea público para mostrar precios ni fotos:

* ``datos/``: el catálogo v3 publicado, con la huella de cada archivo comprobada;
* ``fotos/``: sólo las fotos v1 que el catálogo todavía usa (las v2 ya están en R2).

La app original no cambia; las direcciones se ajustan únicamente en la copia.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path, PurePosixPath

# Límites del plan gratis de Cloudflare Workers (archivos estáticos).
MAX_ARCHIVOS = 20_000
MAX_BYTES = 25 * 1024 * 1024
MANIFEST_SCHEMA = "rpi-consumer-catalog-manifest/v3"
RAW = "https://raw.githubusercontent.com"


class ArmadoError(ValueError):
    """El sitio no se puede publicar completo y sano."""


def _leer(raiz: Path, relativo: str) -> bytes:
    ruta = PurePosixPath(relativo)
    if ruta.is_absolute() or ".." in ruta.parts:
        raise ArmadoError(f"ruta_invalida:{relativo}")
    archivo = raiz / ruta
    if archivo.is_symlink() or not archivo.is_file():
        raise ArmadoError(f"falta:{relativo}")
    return archivo.read_bytes()


def _escribir(destino: Path, relativo: str, contenido: bytes) -> None:
    archivo = destino / relativo
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_bytes(contenido)


def _copiar_datos(datos: Path, destino: Path) -> set[str]:
    """Copia lo que listan los manifests de cada ciudad y devuelve los ids con foto v1."""
    indice = _leer(datos, "cities.json")
    _escribir(destino, "cities.json", indice)
    con_foto: set[str] = set()
    for ciudad in json.loads(indice)["cities"]:
        ruta = str(ciudad["manifest"])
        crudo = _leer(datos, ruta)
        manifest = json.loads(crudo)
        if manifest.get("schema") != MANIFEST_SCHEMA or not manifest.get("files"):
            raise ArmadoError(f"manifest_invalido:{ruta}")
        _escribir(destino, ruta, crudo)
        base = ruta.removesuffix("manifest.json")
        for item in manifest["files"]:
            relativo = base + str(item["path"])
            contenido = _leer(datos, relativo)
            if hashlib.sha256(contenido).hexdigest() != item["sha256"]:
                raise ArmadoError(f"huella_distinta:{relativo}")
            _escribir(destino, relativo, contenido)
            if item["path"] == manifest["search_file"]:
                busqueda = json.loads(contenido)
                clave, foto = busqueda["columns"].index("id"), busqueda["columns"].index("photo")
                con_foto |= {fila[clave] for fila in busqueda["rows"] if isinstance(fila[foto], int) and fila[foto] > 0}
    return con_foto


def _copiar_fotos(fotos: Path, ids: set[str], destino: Path) -> int:
    """Una foto ausente no detiene la publicación: la app muestra su dibujo."""
    copiadas = 0
    for clave in sorted(ids):
        origen = fotos / clave[:2] / f"{clave}.webp"
        if re.fullmatch(r"[0-9a-z_-]{3,}", clave) and origen.is_file() and not origen.is_symlink():
            _escribir(destino, f"{clave[:2]}/{clave}.webp", origen.read_bytes())
            copiadas += 1
    return copiadas


def _cambiar(archivo: Path, antes: str, despues: str) -> None:
    texto = archivo.read_text(encoding="utf-8")
    if texto.count(antes) != 1:
        raise ArmadoError(f"direccion_no_encontrada:{archivo.name}:{antes[:40]}")
    archivo.write_text(texto.replace(antes, despues), encoding="utf-8")


def armar(app: Path, publico: Path, datos: Path, fotos: Path, salida: Path) -> dict[str, int]:
    shutil.copytree(app, salida)
    shutil.copytree(publico, salida, dirs_exist_ok=True)
    ids = _copiar_datos(datos, salida / "datos")
    copiadas = _copiar_fotos(fotos, ids, salida / "fotos")

    _cambiar(salida / "index.html", "<body>", '<body data-catalog-url="./datos/manifest.json">')
    _cambiar(salida / "index.html", f"img-src 'self' data: {RAW} ", "img-src 'self' data: ")
    base = re.search(r'export const PHOTO_BASE = "[^"]+";', (salida / "data.js").read_text(encoding="utf-8"))
    if base is None:
        raise ArmadoError("direccion_no_encontrada:data.js:PHOTO_BASE")
    _cambiar(salida / "data.js", base.group(0), 'export const PHOTO_BASE = "./fotos/";')

    archivos = [ruta for ruta in salida.rglob("*") if ruta.is_file()]
    if len(archivos) > MAX_ARCHIVOS:
        raise ArmadoError(f"demasiados_archivos:{len(archivos)}")
    for ruta in archivos:
        if ruta.stat().st_size > MAX_BYTES:
            raise ArmadoError(f"archivo_muy_grande:{ruta.relative_to(salida)}")
    return {"archivos": len(archivos), "bytes": sum(ruta.stat().st_size for ruta in archivos),
            "fotos_v1": copiadas, "fotos_v1_ausentes": len(ids) - copiadas}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for nombre in ("app", "publico", "datos", "fotos", "salida"):
        parser.add_argument(f"--{nombre}", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(armar(args.app, args.publico, args.datos, args.fotos, args.salida)))
    except ArmadoError as exc:
        raise SystemExit(f"armado_rechazado:{exc}") from exc


if __name__ == "__main__":
    main()
