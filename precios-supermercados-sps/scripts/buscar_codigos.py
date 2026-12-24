"""Paso 2: busca cada código en EAN-DB y guarda la respuesta tal como vino.

Un código se busca una sola vez, así nunca se paga dos veces. Si se acaba el saldo se
detiene; al volver a correrlo sigue donde quedó. La clave sólo viene de EAN_DB_JWT y
sólo viaja en el encabezado. En pantalla salen conteos: nunca códigos ni nombres.
"""
import argparse
import gzip
import json
import os
import re
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

URL = "https://ean-db.com/api/v2/product/"
ESPERAS = (5, 30, 120)


class ErrorDeServicio(RuntimeError):
    pass


class _SinRedirigir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None  # la clave no debe viajar a otro sitio


def limpia_clave(texto):
    """Quita comillas, espacios y "Bearer" pegados de más; nunca muestra la clave."""
    clave = "".join(texto.replace('"', "").replace("'", "").split()).removeprefix("Bearer")
    if not clave:
        raise SystemExit("Falta el secreto EAN_DB_JWT")
    if not re.fullmatch(r"[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+){2}", clave):
        raise SystemExit("EAN_DB_JWT no tiene forma de clave de EAN-DB: deben ser tres partes unidas por puntos")
    return clave


def cliente(clave):
    abre = urllib.request.build_opener(_SinRedirigir).open

    def pide(codigo):
        r = urllib.request.Request(URL + codigo, headers={
            "Authorization": "Bearer " + clave, "Accept": "application/json", "User-Agent": "catalog-lookup/1.0"})
        try:
            with abre(r, timeout=30) as x:
                estado, cuerpo = x.status, x.read()
        except urllib.error.HTTPError as e:
            estado, cuerpo = e.code, e.read()
        except OSError:
            return 599, {}
        try:
            datos = json.loads(cuerpo)
        except ValueError:
            datos = {}
        return estado, datos if isinstance(datos, dict) else {}
    return pide


def leidos(salida):
    """Lo ya buscado; si la última línea quedó cortada, la quita."""
    if not salida.exists():
        return {}
    filas = {}
    buenas = []
    for linea in salida.read_text().splitlines():
        try:
            fila = json.loads(linea)
        except ValueError:
            continue
        filas[fila["codigo"]] = fila
        buenas.append(linea)
    salida.write_text("".join(x + "\n" for x in buenas))
    return filas


def buscar(codigos, salida, api, *, espera=time.sleep, hoy=None, limite=None, hasta=None,
           reloj=time.monotonic, pausa=0.2):
    hoy = hoy or datetime.now(UTC).date().isoformat()
    ya, n, saldo = leidos(salida), Counter(), None
    motivo = "completo"
    with salida.open("a") as f:
        for codigo in codigos:
            if codigo in ya:
                continue
            if limite is not None and sum(n.values()) >= limite:
                motivo = "límite"
                break
            if hasta is not None and reloj() >= hasta:
                motivo = "tiempo"
                break
            for s in (*ESPERAS, None):
                estado, datos = api(codigo)
                if estado in (200, 400, 403, 404) or s is None:
                    break
                espera(s)
            if estado == 403 and "balance is empty" in str((datos.get("error") or {}).get("description")):
                motivo = "sin saldo"
                break
            producto = datos.get("product") if estado == 200 else None
            if estado not in (200, 400, 404) or (estado == 200 and not isinstance(producto, dict)):
                motivo = str((datos.get("error") or {}).get("description") or "sin detalle")[:120]
                raise ErrorDeServicio(f"EAN-DB respondió {estado} ({motivo}); me detuve en {sum(n.values())} códigos nuevos")
            f.write(json.dumps({"codigo": codigo, "fecha": hoy, "estado": estado, "producto": producto},
                               ensure_ascii=False, separators=(", ", ": ")) + "\n")
            f.flush()
            n[estado] += 1
            saldo = datos.get("balance", saldo)
            espera(pausa)
    return {"motivo": motivo, "buscados": sum(n.values()), "encontrados": n[200], "no están": n[404],
            "inválidos": n[400], "saldo": saldo}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("codigos", type=Path)
    p.add_argument("salida", type=Path)
    p.add_argument("--limite", type=int)
    p.add_argument("--desde", type=int, default=0, help="cuántos códigos del inicio ya se buscaron antes")
    p.add_argument("--minutos", type=int, default=300)
    a = p.parse_args()
    clave = limpia_clave(os.environ.get("EAN_DB_JWT", ""))
    codigos = [c["consulta"] for c in json.loads(gzip.decompress(a.codigos.read_bytes()))["codigos"]][a.desde:]
    salida = a.salida
    r = buscar(codigos, salida, cliente(clave), limite=a.limite, hasta=time.monotonic() + a.minutos * 60)
    print(r, "| avance:", len(leidos(salida)), "de", len(codigos))


if __name__ == "__main__":
    main()
