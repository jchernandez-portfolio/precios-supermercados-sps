"""Paso 1: lista limpia de códigos de barras, y de qué súper salió cada uno.

De las tiendas sólo se toma el código. Nada de marca, nombre ni tamaño.
Uso: python scripts/lista_codigos.py CARPETA_DE_CAPTURAS SALIDA.json.gz
"""
import gzip
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

from precios_supermercados.gtin_policy import restricted_circulation_reason
from precios_supermercados.identifiers import canonicalize_gtin

ORIGEN = {"walmart": "publicado", "paiz": "publicado", "la_colonia": "publicado",
          "colonial": "sku", "comisariato_los_andes": "reconstruido"}


def junta(tiendas):
    codigos, fuera = defaultdict(dict), defaultdict(Counter)
    for tienda, valores in tiendas:
        for valor in valores:
            gtin = canonicalize_gtin(valor)
            if not valor:
                fuera[tienda]["sin código"] += 1
            elif gtin is None:
                fuera[tienda]["inválido"] += 1
            elif restricted_circulation_reason(gtin):
                fuera[tienda]["uso interno"] += 1
            else:
                codigos[gtin][tienda] = ORIGEN[tienda]
    return {k: dict(sorted(v.items())) for k, v in codigos.items()}, {k: dict(v) for k, v in fuera.items()}


def consulta(gtin):
    """El código como va impreso: 8, 12, 13 o 14 dígitos."""
    if gtin.startswith("000000"):
        return gtin[6:]
    return gtin[2:] if gtin.startswith("00") else gtin.lstrip("0") if gtin[0] == "0" else gtin


def main():
    tiendas, cortes = [], {}
    for f in sorted(Path(sys.argv[1]).rglob("*.json")):
        if f.name == "full-catalog.json" or f.name.startswith("snapshot"):
            d = json.loads(f.read_text())
            if d["supermarket_id"] not in ORIGEN:
                continue
            if d["result"] != "success" or not d["catalog_complete"]:
                raise SystemExit(f"captura incompleta: {f}")
            tiendas.append((d["supermarket_id"], [p["ean"] for p in d["products"]]))
            cortes[f"{d['supermarket_id']}/{d['location_id']}"] = d["observed_at_utc"]
    if {t for t, _ in tiendas} != set(ORIGEN):
        raise SystemExit("falta la captura de alguna tienda")
    codigos, fuera = junta(tiendas)
    orden = sorted(codigos)
    random.Random(20261224).shuffle(orden)  # orden al azar fijo: los primeros sirven de muestra justa
    datos = {"cortes": cortes, "fuera": fuera,
             "codigos": [{"gtin": g, "consulta": consulta(g), "tiendas": codigos[g]} for g in orden]}
    raw = json.dumps(datos, ensure_ascii=False, separators=(",", ":")).encode()
    Path(sys.argv[2]).write_bytes(gzip.compress(raw, mtime=0))
    print(len(orden), "códigos;", "fuera:", fuera)


if __name__ == "__main__":
    main()
