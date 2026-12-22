"""Copia local de Turso: la página se publica aunque Turso rechace escrituras."""

from __future__ import annotations

import hashlib
import io
import json
import sqlite3
import sys
import zipfile
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT.parent / ".github" / "workflows"
sys.path.insert(0, str(ROOT / "scripts"))

import actualizar_mvp_sqlite_la_colonia as sqlite_updater  # noqa: E402
import actualizar_mvp_turso_la_colonia as remote  # noqa: E402
import preparar_copia_local as copia  # noqa: E402
import rescatar_capturas as rescatar  # noqa: E402
import turso_local  # noqa: E402
from test_actualizar_mvp_turso_la_colonia import product, snapshot  # noqa: E402


@pytest.fixture
def origen(tmp_path: Path) -> str:
    path = tmp_path / "origen.sqlite"
    sqlite_updater.initialize_database(path)
    return turso_local.SCHEME + str(path)


def _persistir(url: str, when: str, run_id: str, price: str) -> dict:
    return remote.persist_snapshot(
        snapshot(when, [product(price=price)]), database_url=url, auth_token="x", run_id=run_id
    )


def _filas(url: str, sql: str) -> list[list[object]]:
    data = remote._pipeline(url, "x", [{"type": "execute", "stmt": remote._stmt(sql)}, {"type": "close"}])
    return remote._execute_rows(data["results"][0])


def test_la_direccion_local_no_usa_la_red(origen: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(remote.urllib.request, "urlopen", lambda *a, **k: pytest.fail("usó la red"))
    assert _persistir(origen, "2026-12-21T11:00:00Z", "1-sps", "10.00")["history_opened"] == 1
    assert _persistir(origen, "2026-12-22T11:00:00Z", "2-sps", "12.00")["history_closed"] == 1
    assert _filas(origen, "SELECT COUNT(*) FROM price_history") == [[2]]


def test_un_error_deshace_todo_el_lote(origen: str) -> None:
    steps = [
        ("begin", "BEGIN IMMEDIATE", ()),
        ("alta", "INSERT INTO supermarkets(supermarket_id,name,country_code) VALUES('x','X','HN')", ()),
        ("guard_falla", "INSERT INTO tabla_inexistente VALUES(1)", ()),
        ("commit", "COMMIT", ()),
    ]
    with pytest.raises(sqlite_updater.SnapshotError, match="turso_invariant_failed:guard_falla"):
        remote._run_batch(origen, "x", steps)
    assert _filas(origen, "SELECT COUNT(*) FROM supermarkets WHERE supermarket_id='x'") == [[0]]


def test_la_direccion_local_exige_un_archivo_existente(tmp_path: Path) -> None:
    with pytest.raises(sqlite_updater.SnapshotError, match="turso_local_missing"):
        _filas(turso_local.SCHEME + str(tmp_path / "no.sqlite"), "SELECT 1")


def test_replica_es_identica_y_no_toca_el_origen(origen: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for n in range(1, 6):
        _persistir(origen, f"2026-12-1{n}T11:00:00Z", f"{n}-sps", f"{10 + n}.00")
    antes = Path(origen.removeprefix(turso_local.SCHEME)).read_bytes()
    monkeypatch.setattr(copia, "PAGINA", 2)
    destino = tmp_path / "copia.sqlite"
    filas = copia.replicar(origen, "x", destino)
    assert Path(origen.removeprefix(turso_local.SCHEME)).read_bytes() == antes
    a, b = (sqlite3.connect(p) for p in (origen.removeprefix(turso_local.SCHEME), destino))
    esquema = "SELECT type,name,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name"
    assert a.execute(esquema).fetchall() == b.execute(esquema).fetchall()
    tablas = [r[0] for r in a.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
    for tabla in tablas:
        assert a.execute(f"SELECT * FROM {tabla} ORDER BY 1").fetchall() == b.execute(f"SELECT * FROM {tabla} ORDER BY 1").fetchall()
    assert filas["price_history"] == 5


def test_replica_falla_si_turso_cambia_mientras_se_copia(origen: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _persistir(origen, "2026-12-21T11:00:00Z", "1-sps", "10.00")
    real, veces = copia._leer, []

    def leer(url, token, sql, args=()):
        filas = real(url, token, sql, args)
        if "FROM products" in sql and not veces:
            veces.append(1)
            _persistir(origen, "2026-12-22T11:00:00Z", "2-sps", "11.00")
        return filas

    monkeypatch.setattr(copia, "_leer", leer)
    with pytest.raises(copia.CopiaError, match="turso_cambio_durante_la_copia"):
        copia.replicar(origen, "x", tmp_path / "copia.sqlite")


def _run(numero: int, persist: str | None, titulo: str = "La Colonia - Actualización MVP") -> dict:
    return {"id": numero, "created_at": f"2026-12-{numero:02d}T11:17:00Z", "titulo": titulo, "persist": persist}


def test_pendientes_son_las_corridas_despues_de_la_ultima_guardada() -> None:
    runs = [_run(24, "failure"), _run(20, "failure"), _run(21, "success"), _run(22, "failure"), _run(23, "skipped")]
    assert copia.pendientes(runs) == [22, 23, 24]


def test_sin_corridas_fallidas_no_hay_pendientes() -> None:
    assert copia.pendientes([_run(21, "success"), _run(20, "failure")]) == []


def test_una_captura_extra_guardada_no_esconde_el_dia_pendiente() -> None:
    runs = [_run(21, "success"), _run(22, "failure"), _run(23, "success", "Captura extra - colonial")]
    assert copia.pendientes(runs) == [22, 23]
    assert copia.pendientes([_run(21, "success"), _run(23, "success", "Captura extra - colonial")]) == []


def _captura(root: Path, run_id: int, when: str, price: str) -> Path:
    base = root / f"daily-acquisition-la_colonia-{run_id}-attempt-1"
    for ciudad, location in (("sps", "la_colonia_sps"), ("tgu", "la_colonia_tgu")):
        (base / ciudad).mkdir(parents=True)
        (base / ciudad / "full-catalog.json").write_bytes(snapshot(when, [product(price=price)], location))
    (base / "acquisition-handoff.json").write_text(json.dumps({
        "schema": "precios-sps-daily-acquisition-handoff/v1", "retailer": "la_colonia",
        "run_id": str(run_id), "run_attempt": 1, "accepted": True}), encoding="utf-8")
    return root


def test_aplica_las_capturas_y_repetir_no_duplica(origen: str, tmp_path: Path) -> None:
    _persistir(origen, "2026-12-21T11:00:00Z", "21-sps", "10.00")
    root = _captura(tmp_path / "c22", 22, "2026-12-22T11:00:00Z", "12.00")
    resultado = copia.aplicar(origen, root, 22, tmp_path / "t1")
    assert {r["captura"]: r["estado"] for r in resultado} == {"22-sps": "aplicada", "22-tgu": "aplicada"}
    otra = copia.aplicar(origen, root, 22, tmp_path / "t2")
    assert {r["estado"] for r in otra} == {"repetida"}
    assert _filas(origen, "SELECT valid_from_utc FROM price_history WHERE location_id='la_colonia_sps' AND valid_to_utc IS NULL") == [["2026-12-22T11:00:00Z"]]


def test_una_captura_rechazada_no_frena_a_las_demas(origen: str, tmp_path: Path) -> None:
    _persistir(origen, "2026-12-23T11:00:00Z", "23-sps", "10.00")
    root = _captura(tmp_path / "c22", 22, "2026-12-22T11:00:00Z", "12.00")
    estados = {r["captura"]: r["estado"] for r in copia.aplicar(origen, root, 22, tmp_path / "t")}
    assert estados == {"22-sps": "omitida:snapshot_out_of_order", "22-tgu": "aplicada"}


def test_aplicar_se_niega_a_escribir_en_turso_real(tmp_path: Path) -> None:
    with pytest.raises(copia.CopiaError, match="solo_copia_local"):
        copia.aplicar("libsql://real.turso.io", tmp_path, 22, tmp_path / "t")


class _GitHub:
    """Respuestas mínimas de la API de GitHub; registra lo que se pidió."""

    def __init__(self, runs: list[dict], artifacts: dict[int, list[tuple[str, bool, bytes]]]) -> None:
        self.runs, self.artifacts, self.pedidos = runs, artifacts, []

    def __call__(self, ruta: str) -> bytes:
        self.pedidos.append(ruta)
        partes = ruta.split("?")[0].split("/")
        if partes[-1] == "runs":
            return json.dumps({"workflow_runs": self.runs}).encode()
        if partes[-1] == "jobs":
            run = next(r for r in self.runs if str(r["id"]) == partes[-2])
            return json.dumps({"jobs": [{"name": "acquire (paiz)", "conclusion": "success"},
                                        {"name": "persist", "conclusion": run["persist"]}]}).encode()
        if partes[-1] == "artifacts":
            lista = self.artifacts[int(partes[-2])]
            return json.dumps({"artifacts": [
                {"id": int(partes[-2]) * 100 + n, "name": name, "expired": expired}
                for n, (name, expired, _) in enumerate(lista)]}).encode()
        numero = int(partes[-2])
        return self.artifacts[numero // 100][numero % 100][2]


def _zip(archivos: dict[str, str]) -> bytes:
    salida = io.BytesIO()
    with zipfile.ZipFile(salida, "w") as paquete:
        for nombre, texto in archivos.items():
            paquete.writestr(nombre, texto)
    return salida.getvalue()


def _api_run(numero: int, persist: str) -> dict:
    return {"id": numero, "created_at": f"2026-12-{numero:02d}T11:17:00Z", "display_title": "La Colonia - Actualización MVP", "persist": persist}


def test_corridas_se_detiene_en_la_ultima_guardada() -> None:
    gh = _GitHub([_api_run(22, "failure"), _api_run(21, "success"), _api_run(20, "failure")], {})
    assert [run["id"] for run in copia.corridas("o/r", gh)] == [22, 21]


def test_descarga_solo_catalogos_vigentes(tmp_path: Path) -> None:
    paquete = _zip({"paiz/snapshot-paiz-proceres.json": "{}", "paiz/respuestas/crudo.json": "x",
                    "../../escape.json": "x", "acquisition-handoff.json": "{}"})
    gh = _GitHub([], {22: [("daily-acquisition-paiz-22-attempt-1", False, paquete),
                           ("daily-acquisition-paiz-22-attempt-2", True, b""),
                           ("supermercados-mvp-22-attempt-1", False, paquete)]})
    copia.descargar("o/r", 22, tmp_path / "h", gh)
    assert sorted(str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*") if p.is_file()) == [
        "h/daily-acquisition-paiz-22-attempt-1/acquisition-handoff.json",
        "h/daily-acquisition-paiz-22-attempt-1/paiz/snapshot-paiz-proceres.json",
    ]


def test_rescate_guarda_cada_corrida_con_su_huella(tmp_path: Path) -> None:
    paquete = _zip({"paiz/snapshot-paiz-proceres.json": "{}", "acquisition-handoff.json": "{}"})
    gh = _GitHub([_api_run(9, "success"), _api_run(8, "success")],
                 {9: [("daily-acquisition-paiz-9-attempt-1", False, paquete)],
                  8: [("daily-acquisition-paiz-8-attempt-1", True, b"")]})
    indice = rescatar.rescatar("o/r", tmp_path, "2026-12-08", gh)
    assert [(run["run_id"], len(run["archivos"])) for run in indice["corridas"]] == [(8, 0), (9, 2)]
    catalogo = next(a for a in indice["corridas"][1]["archivos"] if a["archivo"].endswith("proceres.json"))
    assert catalogo["sha256"] == hashlib.sha256(b"{}").hexdigest()
    assert (tmp_path / catalogo["archivo"]).read_bytes() == b"{}"
    assert "created=%3E%3D2026-12-08" in gh.pedidos[0]


def test_la_publicacion_usa_la_copia_y_nunca_la_sube() -> None:
    flujo = yaml.load((WORKFLOWS / "precios-supermercados-sps-safe-analytics-publication.yml").read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    pasos = {paso["name"]: paso for paso in flujo["jobs"]["publish"]["steps"]}
    nombres = list(pasos)
    preparar, homologar = "Preparar copia temporal si Turso quedó atrás", "Homologar la copia temporal"
    assert nombres.index(preparar) < nombres.index(homologar) < nombres.index("Exportar RPI seguro La Colonia vs Walmart SPS")
    assert '"$RUNNER_TEMP/copia-turso.sqlite"' in pasos[preparar]["run"]
    assert pasos[homologar]["if"] == "${{ env.PUBLICAR_DESDE == 'copia_local' }}"
    assert "local-sqlite:*) ;; *) echo" in pasos[homologar]["run"]
    assert ".sqlite" not in pasos["Publicar artifact RPI seguro"]["with"]["path"]
    assert "actualizar_mvp_turso" not in json.dumps(flujo)


def test_las_capturas_diarias_se_conservan_90_dias() -> None:
    flujo = yaml.load((WORKFLOWS / "precios-supermercados-sps-la-colonia-mvp-update.yml").read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    subida = next(p for p in flujo["jobs"]["acquire"]["steps"] if p["name"] == "Publicar handoff de adquisición")
    assert subida["with"]["retention-days"] == "90"
