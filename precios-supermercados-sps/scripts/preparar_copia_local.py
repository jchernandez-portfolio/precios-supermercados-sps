#!/usr/bin/env python3
"""Arma una copia temporal de Turso con las capturas que Turso no pudo guardar.

Cuando Turso bloquea las escrituras (límite mensual) todavía se puede leer. Si la
última corrida diaria no se guardó, este paso copia Turso a un SQLite temporal,
le aplica en orden las capturas pendientes con el mismo código de persistencia y
deja ``TURSO_DATABASE_URL`` apuntando a la copia para el resto del job. Nunca
escribe en Turso. Si no hay nada pendiente no copia nada y se publica como siempre.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sqlite3
import subprocess
import tempfile
import time
import zipfile
from collections.abc import Callable
from pathlib import Path

import actualizar_mvp_turso_comisariato_los_andes as los_andes
import actualizar_mvp_turso_la_colonia as generic
import actualizar_mvp_turso_paiz as paiz
import turso_local
from actualizar_mvp_sqlite_la_colonia import SnapshotError
from ensamblar_adquisicion_diaria import EXPECTED, HANDOFF_FILE, AssemblyError, assemble

WORKFLOW = "precios-supermercados-sps-la-colonia-mvp-update.yml"
TITULO_EXTRA = "Captura extra"
PAGINA = 5000
INTENTOS = 3

# (cadena, archivo ensamblado, sufijo del run id): mismo orden que el job persist.
CAPTURAS = (
    ("la_colonia", "sps/full-catalog.json", "sps"),
    ("la_colonia", "tgu/full-catalog.json", "tgu"),
    ("los_andes", "los-andes/full-catalog.json", "los-andes"),
    ("colonial", "colonial/full-catalog.json", "colonial"),
    ("walmart", "walmart/snapshot-walmart-sps.json", "walmart-sps"),
    ("walmart", "walmart/snapshot-walmart-tgu-ffaa.json", "walmart-tgu-ffaa"),
    ("walmart", "walmart/snapshot-walmart-tgu-el-sauce.json", "walmart-tgu-el-sauce"),
    ("pricesmart", "pricesmart/snapshot-pricesmart-sps.json", "pricesmart-sps"),
    ("pricesmart", "pricesmart/snapshot-pricesmart-tgu.json", "pricesmart-tgu"),
    ("paiz", "paiz/snapshot-paiz-multiplaza.json", "paiz-multiplaza"),
    ("paiz", "paiz/snapshot-paiz-proceres.json", "paiz-proceres"),
)


class CopiaError(RuntimeError):
    pass


def _leer(url: str, token: str, sql: str, args: tuple[object, ...] = ()) -> list[list[object]]:
    for intento in range(1, INTENTOS + 1):
        try:
            data = generic._pipeline(
                url, token, [{"type": "execute", "stmt": generic._stmt(sql, args)}, {"type": "close"}]
            )
            return generic._execute_rows(data["results"][0])
        except SnapshotError:
            if intento == INTENTOS:
                raise
            time.sleep(5 * intento)
    raise AssertionError("inalcanzable")


def replicar(url: str, token: str, destino: Path) -> dict[str, int]:
    """Copia esquema y filas de Turso a ``destino``; sólo hace SELECT en el origen."""
    objetos = _leer(
        url, token,
        "SELECT type,name,sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%' ORDER BY rowid",
    )
    generic._validate_table_names(name for kind, name, _ in objetos if kind == "table")
    marca_sql = "SELECT COUNT(*),MAX(rowid) FROM scrape_runs"
    marca = _leer(url, token, marca_sql)
    destino.unlink(missing_ok=True)
    con = sqlite3.connect(destino, isolation_level=None)
    filas: dict[str, int] = {}
    try:
        con.execute("PRAGMA synchronous=OFF")
        con.execute("PRAGMA foreign_keys=OFF")
        con.execute("BEGIN")
        for kind, name, sql in objetos:
            if kind != "table":
                continue
            con.execute(str(sql))
            columnas = [row[1] for row in con.execute(f'PRAGMA table_info("{name}")')]
            lista = ",".join(f'"{columna}"' for columna in columnas)
            huecos = ",".join("?" for _ in columnas)
            cursor, total = -1, 0
            while pagina := _leer(
                url, token,
                f'SELECT rowid,{lista} FROM {name} WHERE rowid>? ORDER BY rowid LIMIT {PAGINA}',
                (cursor,),
            ):
                con.executemany(f'INSERT INTO "{name}"({lista}) VALUES({huecos})', [row[1:] for row in pagina])
                cursor, total = int(str(pagina[-1][0])), total + len(pagina)
            filas[str(name)] = total
        for kind, _, sql in objetos:
            if kind != "table":
                con.execute(str(sql))
        con.execute("COMMIT")
        if con.execute("SELECT COUNT(*) FROM pragma_foreign_key_check").fetchone()[0]:
            raise CopiaError("copia_llaves_invalidas")
    finally:
        con.close()
    if _leer(url, token, marca_sql) != marca:
        raise CopiaError("turso_cambio_durante_la_copia")
    return filas


def pendientes(runs: list[dict]) -> list[int]:
    """Corridas posteriores a la última completa guardada, de la más vieja a la más nueva."""
    cola: list[dict] = []
    for run in sorted(runs, key=lambda item: str(item["created_at"]), reverse=True):
        if run["persist"] == "success" and not str(run["titulo"]).startswith(TITULO_EXTRA):
            break
        cola.append(run)
    if all(run["persist"] == "success" for run in cola):
        return []
    return [int(run["id"]) for run in reversed(cola)]


def guardar_captura(url: str, token: str, cadena: str, raw: bytes, clave: str) -> str:
    """Guarda una captura en su orden: ``repetida`` si ya estaba, ``aplicada`` si es nueva.

    El control por producto de la persistencia sólo mira los que cambiaron; aquí se
    rechaza la captura entera si su tienda ya tiene otra más nueva guardada.
    """
    snapshot = json.loads(raw)
    nueva, posteriores = _leer(
        url, token,
        """SELECT (SELECT COUNT(*)=0 FROM scrape_runs WHERE scrape_run_id=?),
                  (SELECT COUNT(*) FROM scrape_runs WHERE location_id=? AND run_status='success'
                    AND julianday(observed_at_utc)>=julianday(?))""",
        (clave, str(snapshot.get("location_id")), str(snapshot.get("observed_at_utc"))),
    )[0]
    if nueva and posteriores:
        raise SnapshotError("snapshot_out_of_order")
    if cadena == "los_andes":
        resumen = los_andes.persist_snapshot(raw, database_url=url, auth_token=token, run_id=clave)
    elif cadena == "paiz":
        resumen = paiz.persist_snapshot(raw, database_url=url, auth_token=token, run_id=clave)
    else:
        resumen = generic.persist_snapshot(
            raw, database_url=url, auth_token=token, run_id=clave, supermarket_id=cadena
        )
    return "repetida" if resumen["replayed"] else "aplicada"


def aplicar(url: str, handoffs: Path, run_id: int, trabajo: Path) -> list[dict[str, str]]:
    """Aplica una corrida a la copia; una captura rechazada no frena a las demás."""
    if not url.startswith(turso_local.SCHEME):
        raise CopiaError("solo_copia_local")
    try:
        cadenas = assemble(handoffs, trabajo, run_id=str(run_id), allow_missing=True)["retailers"]
    except AssemblyError as exc:
        return [{"captura": str(run_id), "estado": f"omitida:{exc}"}]
    resultado: list[dict[str, str]] = []
    for cadena, relativo, sufijo in CAPTURAS:
        if cadena not in cadenas:  # type: ignore[operator]
            continue
        clave = f"{run_id}-{sufijo}"
        raw = (trabajo / relativo).read_bytes()
        try:
            estado = guardar_captura(url, "local", cadena, raw, clave)
        except SnapshotError as exc:
            estado = f"omitida:{exc}"[:200]
        resultado.append({"captura": clave, "estado": estado})
    return resultado


def _gh(ruta: str) -> bytes:
    for intento in range(1, INTENTOS + 1):
        proceso = subprocess.run(["gh", "api", ruta], capture_output=True, check=False)
        if proceso.returncode == 0:
            return proceso.stdout
        time.sleep(3 * intento)
    raise CopiaError(f"github_api_failed:{ruta.split('?')[0]}")


def corridas(repo: str, gh: Callable[[str], bytes] = _gh) -> list[dict]:
    """Corridas terminadas en main hasta la última completa guardada (sólo lectura)."""
    base = f"repos/{repo}/actions"
    lista = json.loads(gh(f"{base}/workflows/{WORKFLOW}/runs?branch=main&status=completed&per_page=60"))
    resultado = []
    for run in lista["workflow_runs"]:
        jobs = json.loads(gh(f"{base}/runs/{run['id']}/jobs?per_page=100"))["jobs"]
        persist = next((job["conclusion"] for job in jobs if job["name"] == "persist"), None)
        item = {"id": run["id"], "created_at": run["created_at"], "titulo": run["display_title"], "persist": persist}
        resultado.append(item)
        if persist == "success" and not item["titulo"].startswith(TITULO_EXTRA):
            break
    return resultado


def descargar(repo: str, run_id: int, destino: Path, gh: Callable[[str], bytes] = _gh) -> None:
    """Baja los handoffs vigentes y extrae sólo los catálogos y la marca de aceptación."""
    base = f"repos/{repo}/actions"
    listado = json.loads(gh(f"{base}/runs/{run_id}/artifacts?per_page=100"))["artifacts"]
    permitidos = {HANDOFF_FILE, *(relativo for archivos in EXPECTED.values() for relativo in archivos)}
    destino.mkdir(parents=True, exist_ok=True)
    for artifact in listado:
        nombre = str(artifact["name"])
        if artifact["expired"] or not nombre.startswith("daily-acquisition-") or "/" in nombre:
            continue
        paquete = destino.parent / "handoff.zip"
        paquete.write_bytes(gh(f"{base}/artifacts/{artifact['id']}/zip"))
        with zipfile.ZipFile(paquete) as archivo:
            for miembro in sorted(permitidos & set(archivo.namelist())):
                salida = destino / nombre / miembro
                salida.parent.mkdir(parents=True, exist_ok=True)
                with archivo.open(miembro) as entrada, salida.open("wb") as copia:
                    shutil.copyfileobj(entrada, copia)
        paquete.unlink()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--copia", type=Path, required=True)
    parser.add_argument("--evidencia", type=Path, required=True)
    parser.add_argument("--forzar", action="store_true", help="usa la copia aunque no haya capturas pendientes")
    args = parser.parse_args()
    repo = os.environ["GITHUB_REPOSITORY"]
    url, token = os.environ.get("TURSO_DATABASE_URL", ""), os.environ.get("TURSO_AUTH_TOKEN", "")
    if not url.strip() or not token.strip():
        raise SystemExit("TURSO_DATABASE_URL/TURSO_AUTH_TOKEN missing")
    cola = pendientes(corridas(repo))
    evidencia: dict[str, object] = {"modo": "turso", "pendientes": cola}
    if cola or args.forzar:
        args.copia.parent.mkdir(parents=True, exist_ok=True)
        filas = replicar(url, token, args.copia)
        local = turso_local.SCHEME + str(args.copia.resolve())
        capturas: list[dict[str, str]] = []
        for run_id in cola:
            with tempfile.TemporaryDirectory() as carpeta:
                descargar(repo, run_id, Path(carpeta) / "handoffs")
                capturas += aplicar(local, Path(carpeta) / "handoffs", run_id, Path(carpeta) / "trabajo")
        evidencia = {"modo": "copia_local", "pendientes": cola, "filas_leidas_turso": filas, "capturas": capturas}
        with Path(os.environ["GITHUB_ENV"]).open("a", encoding="utf-8") as salida:
            salida.write(f"TURSO_DATABASE_URL={local}\nPUBLICAR_DESDE=copia_local\n")
        omitidas = [item for item in capturas if item["estado"].startswith("omitida")]
        print(f"::notice title=Publicación desde copia temporal::{len(cola)} corridas pendientes de guardar en Turso")
        for item in omitidas:
            print(f"::warning title=Captura omitida::{item['captura']} {item['estado']}")
    args.evidencia.parent.mkdir(parents=True, exist_ok=True)
    args.evidencia.write_text(json.dumps(evidencia, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(evidencia, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
