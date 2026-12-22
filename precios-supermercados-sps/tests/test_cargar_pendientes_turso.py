"""Los días que Turso no pudo guardar se cargan solos, en orden y antes del corte del día."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT.parent / ".github" / "workflows"
sys.path.insert(0, str(ROOT / "scripts"))

import actualizar_mvp_sqlite_la_colonia as sqlite_updater  # noqa: E402
import actualizar_mvp_turso_la_colonia as remote  # noqa: E402
import cargar_pendientes_turso as cargar  # noqa: E402
import preparar_copia_local as copia  # noqa: E402
import turso_local  # noqa: E402
from test_copia_local_turso import _captura, _filas, _persistir, _run  # noqa: E402

BLOQUEO = "turso_mutation_failed:drop_incoming_table:{'code': 'BLOCKED'}"


@pytest.fixture
def turso(tmp_path: Path) -> str:
    path = tmp_path / "turso.sqlite"
    sqlite_updater.initialize_database(path)
    url = turso_local.SCHEME + str(path)
    _persistir(url, "2026-12-21T11:00:00Z", "21-sps", "10.00")
    return url


@pytest.fixture(autouse=True)
def _sin_esperas(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cargar.time, "sleep", lambda _: None)


def _bajar(precios: dict[int, str]):
    def bajar(run_id: int, destino: Path) -> None:
        _captura(destino, run_id, f"2026-12-{run_id}T11:00:00Z", precios[run_id])
    return bajar


def _historia(url: str) -> list[list[object]]:
    return _filas(url, "SELECT current_price_minor,valid_from_utc,valid_to_utc FROM price_history "
                       "WHERE location_id='la_colonia_sps' ORDER BY valid_from_utc")


def test_carga_los_dias_en_orden_y_queda_la_historia_completa(turso: str) -> None:
    resultado = cargar.cargar(turso, "x", [22, 23, 24], _bajar({22: "12.00", 23: "12.00", 24: "10.00"}))
    assert [item["captura"] for item in resultado if item["estado"] == "aplicada"] == [
        "22-sps", "22-tgu", "23-sps", "23-tgu", "24-sps", "24-tgu"]
    assert _historia(turso) == [
        [1000, "2026-12-21T11:00:00Z", "2026-12-22T11:00:00Z"],
        [1200, "2026-12-22T11:00:00Z", "2026-12-24T11:00:00Z"],
        [1000, "2026-12-24T11:00:00Z", None],
    ]


def test_repetir_la_carga_no_cambia_nada(turso: str) -> None:
    bajar = _bajar({22: "12.00", 23: "13.00"})
    cargar.cargar(turso, "x", [22, 23], bajar)
    antes = _historia(turso)
    assert {item["estado"] for item in cargar.cargar(turso, "x", [22, 23], bajar)} == {"repetida"}
    assert _historia(turso) == antes


def test_si_turso_sigue_bloqueado_se_detiene_en_la_primera(turso: str, monkeypatch: pytest.MonkeyPatch) -> None:
    llamadas = []

    def bloqueado(*args: object, **kwargs: object) -> dict:
        llamadas.append(kwargs)
        raise sqlite_updater.SnapshotError(BLOQUEO)

    monkeypatch.setattr(remote, "persist_snapshot", bloqueado)
    with pytest.raises(cargar.CargaDetenida, match="BLOCKED") as error:
        cargar.cargar(turso, "x", [22, 23], _bajar({22: "12.00", 23: "13.00"}))
    assert len(llamadas) == 1 and error.value.resultado == []
    assert len(_historia(turso)) == 1


def test_un_corte_de_red_se_reintenta_y_si_sigue_detiene_la_cola(turso: str, monkeypatch: pytest.MonkeyPatch) -> None:
    real, fallas = remote.persist_snapshot, [2]

    def inestable(*args: object, **kwargs: object) -> dict:
        if fallas[0]:
            fallas[0] -= 1
            raise sqlite_updater.SnapshotError("turso_connection_failed:timeout")
        return real(*args, **kwargs)

    monkeypatch.setattr(remote, "persist_snapshot", inestable)
    assert {i["estado"] for i in cargar.cargar(turso, "x", [22], _bajar({22: "12.00"}))} == {"aplicada"}
    fallas[0] = 99
    with pytest.raises(cargar.CargaDetenida, match="turso_connection_failed"):
        cargar.cargar(turso, "x", [23], _bajar({23: "13.00"}))
    assert len(_historia(turso)) == 2


def test_nunca_mete_un_dia_viejo_encima_de_uno_mas_nuevo(turso: str) -> None:
    # El 23 no cambió el precio: el guard por producto no lo notaría y el 22 quedaría como vigente.
    _persistir(turso, "2026-12-23T11:00:00Z", "23-sps", "10.00")
    resultado = {i["captura"]: i["estado"] for i in cargar.cargar(turso, "x", [22], _bajar({22: "12.00"}))}
    assert resultado == {"22-sps": "omitida:snapshot_out_of_order", "22-tgu": "aplicada"}
    assert _historia(turso) == [[1000, "2026-12-21T11:00:00Z", None]]


def test_la_copia_temporal_respeta_el_mismo_orden(turso: str, tmp_path: Path) -> None:
    _persistir(turso, "2026-12-23T11:00:00Z", "23-sps", "10.00")
    root = _captura(tmp_path / "c", 22, "2026-12-22T11:00:00Z", "12.00")
    estados = {i["captura"]: i["estado"] for i in copia.aplicar(turso, root, 22, tmp_path / "t")}
    assert estados["22-sps"] == "omitida:snapshot_out_of_order"


def test_un_dia_sin_archivos_se_avisa_y_no_frena_a_los_demas(turso: str) -> None:
    def bajar(run_id: int, destino: Path) -> None:
        destino.mkdir(parents=True, exist_ok=True)
        if run_id == 23:
            _bajar({23: "13.00"})(run_id, destino)

    resultado = cargar.cargar(turso, "x", [22, 23], bajar)
    assert resultado[0]["captura"] == "22" and resultado[0]["estado"].startswith("omitida:")
    assert [i["estado"] for i in resultado[1:]] == ["aplicada", "aplicada"]


def test_un_problema_que_no_es_de_la_captura_detiene_la_cola(turso: str, monkeypatch: pytest.MonkeyPatch) -> None:
    def falla(*args: object, **kwargs: object) -> dict:
        raise sqlite_updater.SnapshotError("paiz_schema_migration_required")

    monkeypatch.setattr(remote, "persist_snapshot", falla)
    with pytest.raises(cargar.CargaDetenida, match="paiz_schema_migration_required"):
        cargar.cargar(turso, "x", [22], _bajar({22: "12.00"}))


def test_una_captura_invalida_se_omite_sin_frenar_a_las_demas(turso: str) -> None:
    def bajar(run_id: int, destino: Path) -> None:
        _bajar({22: "12.00"})(run_id, destino)
        archivo = next(destino.glob("*/sps/full-catalog.json"))
        archivo.write_text(archivo.read_text(encoding="utf-8").replace('"catalog_complete": true', '"catalog_complete": false')
                           .replace('"catalog_complete":true', '"catalog_complete":false'), encoding="utf-8")

    estados = {i["captura"]: i["estado"] for i in cargar.cargar(turso, "x", [22], bajar)}
    assert estados["22-sps"].startswith("omitida:") and estados["22-tgu"] == "aplicada"


def test_solo_cuentan_las_corridas_anteriores_a_la_actual() -> None:
    runs = [_run(21, "success"), _run(22, "failure"), _run(23, "failure"), _run(24, "failure")]
    assert cargar.anteriores(runs, actual=23) == [22]
    assert cargar.anteriores([_run(21, "success")], actual=23) == []


def test_main_detenido_falla_y_deja_evidencia(turso: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    for name, value in {"GITHUB_REPOSITORY": "o/r", "GITHUB_RUN_ID": "24", "TURSO_DATABASE_URL": turso, "TURSO_AUTH_TOKEN": "x"}.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(cargar, "corridas", lambda repo: [_run(21, "success"), _run(22, "failure"), _run(23, "failure")])
    precios = {22: "12.00", 23: "13.00"}
    monkeypatch.setattr(cargar, "descargar", lambda repo, run_id, destino: _bajar(precios)(run_id, destino))
    real = remote.persist_snapshot

    def bloquea_el_23(*args: object, **kwargs: object) -> dict:
        if str(kwargs["run_id"]).startswith("23"):
            raise sqlite_updater.SnapshotError(BLOQUEO)
        return real(*args, **kwargs)

    monkeypatch.setattr(remote, "persist_snapshot", bloquea_el_23)
    evidencia = tmp_path / "e" / "pendientes.json"
    monkeypatch.setattr(sys, "argv", ["x", "--evidencia", str(evidencia)])
    with pytest.raises(SystemExit) as salida:
        cargar.main()
    assert salida.value.code == 1
    datos = json.loads(evidencia.read_text(encoding="utf-8"))
    assert datos["pendientes"] == [22, 23] and "BLOCKED" in datos["detenida"]
    assert [i["captura"] for i in datos["capturas"]] == ["22-sps", "22-tgu"]
    assert "::error" in capsys.readouterr().out


def test_el_corte_diario_carga_lo_pendiente_antes_de_guardar_el_dia() -> None:
    flujo = yaml.load((WORKFLOWS / "precios-supermercados-sps-la-colonia-mvp-update.yml").read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    persist = flujo["jobs"]["persist"]
    assert persist["permissions"] == {"contents": "read", "actions": "read"}
    nombres = [paso.get("name") for paso in persist["steps"]]
    paso = persist["steps"][nombres.index("Cargar en orden los días pendientes")]
    assert nombres.index("Asegurar esquema Paiz en Turso") < nombres.index(paso["name"])
    assert nombres.index(paso["name"]) < nombres.index("Validar todos los destinos Turso antes de escribir")
    assert "python scripts/cargar_pendientes_turso.py" in paso["run"]
    # Si la cola se detiene, el corte de hoy no se guarda: pasa a ser otro pendiente.
    assert "continue-on-error" not in paso and "if" not in paso
