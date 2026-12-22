"""Capturas extra de la tarde y día operativo del respaldo (2026-12-22).

La Colonia cambia precios jueves y viernes, y Colonial miércoles y jueves. El
Worker pide esas cadenas a las 19:07 Honduras. Además, el respaldo de GitHub que
llegaba pasada la medianoche ya no lanza un segundo corte completo.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT.parent / ".github" / "workflows"
ALL = ["la_colonia", "los_andes", "paiz", "colonial", "walmart", "pricesmart"]
SCOPES = {
    "todas": ALL,
    "la_colonia": ["la_colonia"],
    "colonial": ["colonial"],
    "la_colonia_y_colonial": ["la_colonia", "colonial"],
}


def _load(name: str) -> dict:
    return yaml.load((WORKFLOWS / name).read_text(encoding="utf-8"), Loader=yaml.BaseLoader)


DAILY = _load("precios-supermercados-sps-la-colonia-mvp-update.yml")


def test_scope_is_a_closed_list_and_defaults_to_every_retailer() -> None:
    scope = DAILY["on"]["workflow_dispatch"]["inputs"]["cadenas"]
    assert scope["type"] == "choice"
    assert scope["default"] == "todas"
    assert scope["options"] == list(SCOPES)


@pytest.mark.parametrize("scope", ["", *SCOPES])
def test_matrix_only_captures_the_requested_retailers(scope: str) -> None:
    expression = DAILY["jobs"]["acquire"]["strategy"]["matrix"]["retailer"]
    cases = dict(re.findall(r"inputs\.cadenas == '(\w+)' && '(\[[^']*\])'", expression))
    fallback = re.search(r"\|\| '(\[[^']*\])' \) \}\}$", expression)
    assert fallback is not None
    assert json.loads(cases.get(scope, fallback.group(1))) == SCOPES.get(scope, ALL)


def test_extra_runs_have_the_title_that_other_workflows_ignore() -> None:
    assert "format('Captura extra - {0}', inputs.cadenas)" in DAILY["run-name"]
    assert "'La Colonia - Actualización MVP'" in DAILY["run-name"]
    operator = (WORKFLOWS / "precios-supermercados-sps-production-operator.yml").read_text(encoding="utf-8")
    specs = (WORKFLOWS / "precios-supermercados-sps-pricesmart-specs-weekly.yml").read_text(encoding="utf-8")
    assert "startsWith('Captura extra')" in operator and "!isExtraCapture(run)" in operator
    assert "startswith('Captura extra')" in specs and "displayTitle" in specs


def _recover(now: str, runs: list[dict]) -> list[str]:
    script = _load("precios-supermercados-sps-production-operator.yml")["jobs"]["recover"]["steps"][0]["with"]["script"]
    harness = """
const [now, runs, script] = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const Real = Date;
class Fake extends Real { constructor(...a) { a.length ? super(...a) : super(now); } }
const out = [];
const github = { rest: { actions: {
  listWorkflowRuns: async () => ({ data: { workflow_runs: runs } }),
  createWorkflowDispatch: async () => out.push('dispatch'),
  reRunWorkflowFailedJobs: async ({ run_id }) => out.push('rerun:' + run_id),
} } };
const core = { info() {}, setFailed: (m) => out.push('failed:' + m) };
const AsyncFunction = (async () => {}).constructor;
new AsyncFunction('github', 'context', 'core', 'Date', script)(
  github, { repo: { owner: 'o', repo: 'r' } }, core, Fake,
).then(() => console.log(JSON.stringify(out)));
"""
    result = subprocess.run(
        ["node", "-e", harness], input=json.dumps([now, runs, script]), capture_output=True, text=True, timeout=60
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def _run(run_id: int, created: str, conclusion: str = "success", **extra: object) -> dict:
    return {
        "id": run_id, "created_at": created, "conclusion": conclusion, "status": "completed",
        "event": "workflow_dispatch", "run_attempt": 1, "display_title": "La Colonia - Actualización MVP", **extra,
    }


CUT = "2026-12-10T11:17:36Z"  # 05:17 Honduras


@pytest.mark.skipif(shutil.which("node") is None, reason="node no disponible")
@pytest.mark.parametrize(
    ("now", "runs", "expected"),
    [
        # Caso real del 11-dic: respaldo a la 01:07 con el corte del 10 ya hecho.
        ("2026-12-11T07:07:38Z", [_run(1, CUT)], []),
        ("2026-12-11T07:07:38Z", [_run(1, CUT, "failure")], ["rerun:1"]),
        ("2026-12-10T14:17:00Z", [_run(1, CUT)], []),
        ("2026-12-10T14:17:00Z", [_run(1, CUT, "failure")], ["rerun:1"]),
        ("2026-12-10T18:17:00Z", [_run(1, CUT, "failure", run_attempt=3)], []),
        # Sin corte del día: lo arranca, salvo que el de las 05:17 esté por llegar.
        ("2026-12-10T14:17:00Z", [_run(1, "2026-12-09T11:17:00Z")], ["dispatch"]),
        ("2026-12-10T11:10:00Z", [_run(1, "2026-12-09T11:17:00Z")], []),
        # Una captura extra no sustituye al corte ni se reintenta.
        (
            "2026-12-11T03:00:00Z",
            [
                _run(2, "2026-12-11T01:07:00Z", display_title="Captura extra - la_colonia_y_colonial"),
                _run(1, CUT, "failure"),
            ],
            ["rerun:1"],
        ),
        (
            "2026-12-11T03:00:00Z",
            [
                _run(2, "2026-12-11T01:07:00Z", "failure", display_title="Captura extra - colonial"),
                _run(1, CUT),
            ],
            [],
        ),
    ],
)
def test_operator_reviews_the_operational_day(now: str, runs: list[dict], expected: list[str]) -> None:
    assert _recover(now, runs) == expected
