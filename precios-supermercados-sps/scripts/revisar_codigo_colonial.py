"""Revisión de sólo lectura: ¿la ficha pública de Colonial trae el código de barras?

Una petición por segundo, respeta robots.txt y se detiene ante cualquier respuesta que no sea 200.
Sólo imprime conteos: nunca códigos ni nombres.
"""
import json
import re
import time
from collections import Counter

import requests

from precios_supermercados.identifiers import canonicalize_gtin

ORIGIN = "https://supercolonial.com"
S = requests.Session()
S.headers["User-Agent"] = "PreciosSupermercadosSPS/ColonialCatalog (public; sequential)"
REGLAS = []


def permitido(path):
    hit = [(len(p), ok) for p, ok in REGLAS if re.match(re.escape(p).replace(r"\*", ".*").replace(r"\$", "$"), path)]
    return max(hit)[1] if hit else True


def get(path):
    if not permitido(path):
        raise SystemExit("robots no permite " + path.split("?")[0].split("/")[1])
    time.sleep(1)
    r = S.get(ORIGIN + path, timeout=20, allow_redirects=False)
    if r.status_code != 200:
        raise SystemExit(f"detenido: http {r.status_code}")
    return r.text


activo = ultimo = None
for linea in get("/robots.txt").splitlines():
    k, _, v = linea.split("#")[0].partition(":")
    k, v = k.strip().lower(), v.strip()
    if k == "user-agent":
        activo = v == "*" or (activo and ultimo == "user-agent")
    elif k in ("allow", "disallow") and activo and v:
        REGLAS.append((v, k == "allow"))
    if k:
        ultimo = k
print("robots leído; reglas:", len(REGLAS))
muestra = []
for pagina in range(1, 38):
    p = json.loads(get(f"/products.json?limit=250&page={pagina}"))["products"]
    malos = [x for x in p if canonicalize_gtin(str(x["variants"][0].get("sku") or "").strip()) is None][:3]
    muestra += malos + [x for x in p[:: max(1, len(p) // 7)] if x not in malos][:7]
r, campos = Counter(), set()
for n, p in enumerate(muestra):
    v = json.loads(get(f"/products/{p['handle']}.js"))["variants"]
    for x in v:
        campos |= set(x)
        b, s = str(x.get("barcode") or "").strip(), str(x.get("sku") or "").strip()
        sv, bv = canonicalize_gtin(s) is not None, canonicalize_gtin(b) is not None
        r["variantes"] += 1
        r["campo barcode presente"] += "barcode" in x
        r["barcode con valor"] += bool(b)
        r["barcode GS1 válido"] += bv
        r["barcode igual al sku"] += bool(b) and b == s
        r["barcode válido distinto del sku"] += bv and b != s
        r["sku válido"] += sv
        r["sku no válido"] += not sv
        r["sku no válido pero barcode válido"] += bv and not sv
    if n < 2:
        y = json.loads(get(f"/products/{p['handle']}.json"))["product"]["variants"]
        r["json: campo presente"] += sum("barcode" in x for x in y)
        r["json: con valor"] += sum(bool(x.get("barcode")) for x in y)
        h = get(f"/products/{p['handle']}")
        for w in ("barcode", "gtin", "ean13", "metafield", "application/ld+json"):
            r["html " + w] += len(re.findall(re.escape(w), h, re.I))
        i = h.find(str(v[0]["sku"]))
        while i >= 0:
            print("contexto:", re.sub(r"\d", "#", re.sub(r"\s+", " ", h[max(0, i - 90):i + 30])))
            i = h.find(str(v[0]["sku"]), i + 1)
        r["html: sku visible"] += bool(v[0].get("sku")) and str(v[0]["sku"]) in h
print("campos .js:", sorted(campos))
for k, n in r.items():
    print(k, n)
