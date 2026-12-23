"""Extiende la auditoría histórica de workflows sin degradar sus invariantes."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest
import yaml

BASE_PATH = Path(__file__).with_name("_workflow_security_audit_base.py")
SPEC = importlib.util.spec_from_file_location("_workflow_security_audit_base", BASE_PATH)
assert SPEC is not None and SPEC.loader is not None
base = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(base)

base.PRODUCTION_OPERATOR_WORKFLOW = "precios-supermercados-sps-production-operator.yml"
base.PRODUCTION_UPDATE_REQUEST = (
    "precios-supermercados-sps/.automation/production-update-request.json"
)
base.SAFE_ANALYTICS_WORKFLOW = "precios-supermercados-sps-safe-analytics-publication.yml"
base.RPI_PUBLICATION_REQUEST = (
    "precios-supermercados-sps/.automation/rpi-publication-request.json"
)
base.PORTFOLIO_DATA_SYNC_WORKFLOW = "precios-supermercados-sps-portfolio-data-sync.yml"
base.TURSO_WEEKLY_INTEGRITY_WORKFLOW = "precios-supermercados-sps-turso-weekly-integrity.yml"
base.EXPECTED_PERMISSIONS[base.PRODUCTION_OPERATOR_WORKFLOW] = {
    "actions": "write",
    "contents": "read",
}
base.EXPECTED_TRIGGERS[base.PRODUCTION_OPERATOR_WORKFLOW] = {"push", "schedule"}
# actions: read para buscar corridas diarias que Turso no guardó (copia temporal).
base.EXPECTED_PERMISSIONS[base.SAFE_ANALYTICS_WORKFLOW] = {"actions": "read", "contents": "read"}
base.CAPTURE_RESCUE_WORKFLOW = "precios-supermercados-sps-rescatar-capturas.yml"
base.EXPECTED_PERMISSIONS[base.CAPTURE_RESCUE_WORKFLOW] = {"actions": "read", "contents": "read"}
base.EXPECTED_TRIGGERS[base.CAPTURE_RESCUE_WORKFLOW] = {"workflow_dispatch"}
base.EXPECTED_TRIGGERS[base.SAFE_ANALYTICS_WORKFLOW] = {
    "workflow_run", "workflow_dispatch", "push"
}
base.ALLOWED_SECRET_REFERENCES[base.SAFE_ANALYTICS_WORKFLOW] = {
    base.TURSO_DATABASE_URL_SECRET,
    base.TURSO_AUTH_TOKEN_SECRET,
}
base.EXPECTED_PERMISSIONS[base.PORTFOLIO_DATA_SYNC_WORKFLOW] = {
    "actions": "read",
    "contents": "write",
}
base.EXPECTED_TRIGGERS[base.PORTFOLIO_DATA_SYNC_WORKFLOW] = {"workflow_run"}
# Lanzar la copia de Cloudflare al publicar precios nuevos (2026-12-22).
base.ALLOWED_JOB_PERMISSIONS[base.PORTFOLIO_DATA_SYNC_WORKFLOW] = {"cloudflare": {"actions": "write"}}
base.EXPECTED_TRIGGERS[base.HOMOLOGATION_REFRESH_WORKFLOW] = {
    "workflow_dispatch", "workflow_run", "push"
}
base.EXPECTED_PERMISSIONS[base.TURSO_WEEKLY_INTEGRITY_WORKFLOW] = {"contents": "read"}
base.EXPECTED_TRIGGERS[base.TURSO_WEEKLY_INTEGRITY_WORKFLOW] = {"schedule", "workflow_dispatch"}
base.ALLOWED_SECRET_REFERENCES[base.TURSO_WEEKLY_INTEGRITY_WORKFLOW] = {
    base.TURSO_DATABASE_URL_SECRET,
    base.TURSO_AUTH_TOKEN_SECRET,
}
base.PRICESMART_SPECS_WORKFLOW = "precios-supermercados-sps-pricesmart-specs-weekly.yml"
base.PRICESMART_SPECS_AUTHORIZATION = (
    "precios-supermercados-sps/.automation/pricesmart-specs-capture-authorization.json"
)
base.EXPECTED_PERMISSIONS[base.PRICESMART_SPECS_WORKFLOW] = {
    "actions": "read",
    "contents": "read",
}
base.EXPECTED_TRIGGERS[base.PRICESMART_SPECS_WORKFLOW] = {"schedule", "workflow_dispatch"}
base.ALLOWED_SECRET_REFERENCES[base.PRICESMART_SPECS_WORKFLOW] = {
    base.TURSO_DATABASE_URL_SECRET,
    base.TURSO_AUTH_TOKEN_SECRET,
}
base.PRODUCT_IMAGES_WORKFLOW = "precios-supermercados-sps-product-images.yml"
base.PRODUCT_IMAGES_SYNC_WORKFLOW = "precios-supermercados-sps-product-images-sync.yml"
base.PRODUCT_IMAGES_AUTHORIZATION = (
    "precios-supermercados-sps/.automation/product-images-capture-authorization.json"
)
base.EXPECTED_PERMISSIONS[base.PRODUCT_IMAGES_WORKFLOW] = {"contents": "read"}
base.EXPECTED_TRIGGERS[base.PRODUCT_IMAGES_WORKFLOW] = {"schedule", "workflow_dispatch"}
base.ALLOWED_SECRET_REFERENCES[base.PRODUCT_IMAGES_WORKFLOW] = {
    base.TURSO_DATABASE_URL_SECRET,
    base.TURSO_AUTH_TOKEN_SECRET,
}
base.EXPECTED_PERMISSIONS[base.PRODUCT_IMAGES_SYNC_WORKFLOW] = {
    "actions": "read",
    "contents": "read",
}
base.EXPECTED_TRIGGERS[base.PRODUCT_IMAGES_SYNC_WORKFLOW] = {"workflow_run", "workflow_dispatch"}
R2_SECRETS = {"R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY"}
base.ALLOWED_SECRET_REFERENCES[base.PRODUCT_IMAGES_SYNC_WORKFLOW] = set(R2_SECRETS)
base.ALLOWED_VAR_REFERENCES[base.PRODUCT_IMAGES_SYNC_WORKFLOW] = {"R2_PUBLIC_BASE_URL"}
PRODUCT_IMAGES_SYNC_CHECKOUT = {
    "ref": "${{ github.event.workflow_run.head_sha || github.sha }}",
    "path": "source",
    "sparse-checkout": "precios-supermercados-sps/scripts/subir_fotos_r2.py",
    "sparse-checkout-cone-mode": "false",
    "persist-credentials": "false",
}
base.IDENTITY_AUDIT_WORKFLOW = "precios-supermercados-sps-identity-audit.yml"
base.EXPECTED_PERMISSIONS[base.IDENTITY_AUDIT_WORKFLOW] = {"contents": "read"}
base.EXPECTED_TRIGGERS[base.IDENTITY_AUDIT_WORKFLOW] = {"workflow_dispatch"}
base.ALLOWED_SECRET_REFERENCES[base.IDENTITY_AUDIT_WORKFLOW] = {
    base.TURSO_DATABASE_URL_SECRET,
    base.TURSO_AUTH_TOKEN_SECRET,
}
base.SIZE_DECISIONS_WORKFLOW = "precios-supermercados-sps-size-decisions.yml"
base.EXPECTED_PERMISSIONS[base.SIZE_DECISIONS_WORKFLOW] = {"contents": "read"}
base.EXPECTED_TRIGGERS[base.SIZE_DECISIONS_WORKFLOW] = {"workflow_dispatch"}
base.ALLOWED_JOB_PERMISSIONS[base.SIZE_DECISIONS_WORKFLOW] = {"apply": {"contents": "read", "actions": "write"}}
base.ALLOWED_SECRET_REFERENCES[base.SIZE_DECISIONS_WORKFLOW] = {
    base.TURSO_DATABASE_URL_SECRET,
    base.TURSO_AUTH_TOKEN_SECRET,
}
base.VERIFIED_PRODUCTS_WORKFLOW = "precios-supermercados-sps-verified-products.yml"
base.EXPECTED_PERMISSIONS[base.VERIFIED_PRODUCTS_WORKFLOW] = {"contents": "read"}
base.EXPECTED_TRIGGERS[base.VERIFIED_PRODUCTS_WORKFLOW] = {"workflow_dispatch"}
base.ALLOWED_JOB_PERMISSIONS[base.VERIFIED_PRODUCTS_WORKFLOW] = {"save": {"contents": "write"}}
base.ALLOWED_SECRET_REFERENCES[base.VERIFIED_PRODUCTS_WORKFLOW] = {
    base.TURSO_DATABASE_URL_SECRET,
    base.TURSO_AUTH_TOKEN_SECRET,
}
base.SIZE_QUEUE_WORKFLOW = "precios-supermercados-sps-size-queue.yml"
base.EXPECTED_PERMISSIONS[base.SIZE_QUEUE_WORKFLOW] = {"contents": "write"}
base.EXPECTED_TRIGGERS[base.SIZE_QUEUE_WORKFLOW] = {"workflow_run", "workflow_dispatch"}
base.ALLOWED_SECRET_REFERENCES[base.SIZE_QUEUE_WORKFLOW] = {
    base.TURSO_DATABASE_URL_SECRET,
    base.TURSO_AUTH_TOKEN_SECRET,
    "ANTHROPIC_API_KEY",
    "GEMINI_API_KEY",
}
SIZE_QUEUE_CHECKOUTS = [
    {"ref": "main", "path": "source", "persist-credentials": "false"},
    {"ref": "revision-tamanos", "path": "cola", "fetch-depth": "1"},
]
base.PAGES_WORKFLOW = "precios-supermercados-sps-pages.yml"
base.EXPECTED_PERMISSIONS[base.PAGES_WORKFLOW] = {"contents": "write"}
base.EXPECTED_TRIGGERS[base.PAGES_WORKFLOW] = {"push", "workflow_dispatch"}
base.CLOUDFLARE_PAGE_WORKFLOW = "precios-supermercados-sps-pagina-cloudflare.yml"
base.EXPECTED_PERMISSIONS[base.CLOUDFLARE_PAGE_WORKFLOW] = {"contents": "read"}
base.EXPECTED_TRIGGERS[base.CLOUDFLARE_PAGE_WORKFLOW] = {"push", "workflow_dispatch"}
CLOUDFLARE_PAGE_CHECKOUTS = [
    {"ref": "${{ github.sha }}", "path": "source", "persist-credentials": "false"},
    {"ref": "portfolio-data", "path": "data", "fetch-depth": "1",
     "sparse-checkout": "precios-supermercados-sps/published/rpi/v3", "persist-credentials": "false"},
    {"ref": "product-images", "path": "fotos", "fetch-depth": "1", "sparse-checkout": "img", "persist-credentials": "false"},
]
base.ALLOWED_SECRET_REFERENCES[base.CLOUDFLARE_PAGE_WORKFLOW] = {"CLOUDFLARE_API_TOKEN", "R2_ACCOUNT_ID"}
base.ARCHIVE_EVIDENCE_WORKFLOW = "precios-supermercados-sps-archive-evidence.yml"
base.EXPECTED_PERMISSIONS[base.ARCHIVE_EVIDENCE_WORKFLOW] = {"contents": "write"}
base.EXPECTED_TRIGGERS[base.ARCHIVE_EVIDENCE_WORKFLOW] = {"workflow_dispatch"}
base.DATA_QUALITY_WORKFLOW = "precios-supermercados-sps-data-quality.yml"
base.EXPECTED_PERMISSIONS[base.DATA_QUALITY_WORKFLOW] = {"contents": "write"}
base.EXPECTED_TRIGGERS[base.DATA_QUALITY_WORKFLOW] = {"schedule", "workflow_run", "workflow_dispatch"}
DATA_QUALITY_CHECKOUTS = [
    {"ref": "main", "path": "source", "persist-credentials": "false"},
    {"ref": "portfolio-data", "path": "data", "fetch-depth": "1",
     "sparse-checkout": "precios-supermercados-sps/published/rpi/v3", "persist-credentials": "false"},
    {"ref": "calidad-datos", "path": "calidad", "fetch-depth": "1"},
]
base.OFFICIAL_DATA_WORKFLOW = "precios-supermercados-sps-official-product-data.yml"
base.EXPECTED_PERMISSIONS[base.OFFICIAL_DATA_WORKFLOW] = {"contents": "read"}
base.EXPECTED_TRIGGERS[base.OFFICIAL_DATA_WORKFLOW] = {"workflow_dispatch"}
OFFICIAL_DATA_CHECKOUTS = [
    {"ref": "${{ github.sha }}", "path": "source", "persist-credentials": "false"},
    {"ref": "portfolio-data", "path": "data", "fetch-depth": "1",
     "sparse-checkout": "precios-supermercados-sps/published/rpi/v3", "persist-credentials": "false"},
]


def _checkout_identity_with_derived_workflows() -> None:
    """Conserva el audit histórico y reconoce derivados y publicadores aislados."""

    derived_ref = "${{ github.event_name == 'workflow_run' && github.event.workflow_run.head_sha || github.sha }}"
    for path, workflow in base.workflows():
        checkout_steps = [
            step
            for step in base.steps(workflow)
            if str(step.get("uses", "")).startswith("actions/checkout@")
        ]
        if path.name == base.PORTFOLIO_DATA_SYNC_WORKFLOW:
            assert len(checkout_steps) == 1
            assert checkout_steps[0]["uses"] == "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"
            assert checkout_steps[0]["with"] == {
                "ref": "portfolio-data",
                "path": "portfolio-data",
                "fetch-depth": "1",
            }
            continue
        if path.name == base.PRODUCT_IMAGES_SYNC_WORKFLOW:
            # Sólo el script de subida de la misma revisión, sin credenciales.
            assert len(checkout_steps) == 1
            assert checkout_steps[0]["with"] == PRODUCT_IMAGES_SYNC_CHECKOUT
            continue
        if path.name == base.DATA_QUALITY_WORKFLOW:
            # Código de main sin credenciales; ramas de datos sólo como archivos; sólo
            # la rama `calidad-datos` conserva credenciales para su commit.
            assert [step["with"] for step in checkout_steps] == DATA_QUALITY_CHECKOUTS
            continue
        if path.name == base.CLOUDFLARE_PAGE_WORKFLOW:
            # Código de la misma revisión; precios y fotos públicos sólo como archivos.
            assert [step["with"] for step in checkout_steps] == CLOUDFLARE_PAGE_CHECKOUTS
            continue
        if path.name == base.OFFICIAL_DATA_WORKFLOW:
            # Código de la misma revisión y catálogo público sólo como archivos, ambos sin credenciales.
            assert [step["with"] for step in checkout_steps] == OFFICIAL_DATA_CHECKOUTS
            continue
        if path.name == base.SIZE_QUEUE_WORKFLOW:
            # Código de main sin credenciales; sólo la rama pública de la cola
            # conserva credenciales para su commit.
            assert [step["with"] for step in checkout_steps] == SIZE_QUEUE_CHECKOUTS
            continue
        if path.name == base.AUDIT_WORKFLOW:
            assert len(checkout_steps) == 1
            assert checkout_steps[0]["with"] == {
                "ref": "${{ github.sha }}",
                "persist-credentials": "false",
                "fetch-depth": "0",
            }
            continue
        if path.name in {base.HOMOLOGATION_REFRESH_WORKFLOW, base.SAFE_ANALYTICS_WORKFLOW}:
            assert len(checkout_steps) == 1
            assert checkout_steps[0]["with"] == {
                "ref": derived_ref,
                "persist-credentials": "false",
            }
            continue

        assert checkout_steps, path.name
        for step in checkout_steps:
            inputs = step.get("with")
            assert isinstance(inputs, dict)
            assert inputs == {"ref": "${{ github.sha }}", "persist-credentials": "false"}


base.test_checkout_identity_is_immutable_and_credentials_are_not_persisted = (
    _checkout_identity_with_derived_workflows
)

for name, value in vars(base).items():
    if name.startswith("test_"):
        globals()[name] = value


def test_production_operator_is_main_only_closed_and_least_privilege() -> None:
    path = base.WORKFLOW_DIR / base.PRODUCTION_OPERATOR_WORKFLOW
    workflow = base.load_workflow(path)
    assert workflow["permissions"] == {"actions": "write", "contents": "read"}
    assert workflow["concurrency"] == {
        "group": "precios-sps-production-operator",
        "cancel-in-progress": "false",
    }
    assert workflow["on"] == {
        "push": {
            "branches": ["main"],
            "paths": [base.PRODUCTION_UPDATE_REQUEST],
        },
        "schedule": [
            {"cron": "17 14 * * *"},
            {"cron": "17 18 * * *"},
        ],
    }
    operator_jobs = base.jobs(workflow)
    assert set(operator_jobs) == {"dispatch", "recover"}
    dispatch = operator_jobs["dispatch"]
    recover = operator_jobs["recover"]
    assert dispatch["if"] == (
        "${{ github.repository == 'jchernandez-portfolio/precios-supermercados-sps' && "
        "github.ref == 'refs/heads/main' && github.event_name == 'push' }}"
    )
    assert recover["if"] == (
        "${{ github.repository == 'jchernandez-portfolio/precios-supermercados-sps' && "
        "github.ref == 'refs/heads/main' && github.event_name == 'schedule' }}"
    )
    assert dispatch["timeout-minutes"] == "5"
    assert recover["timeout-minutes"] == "5"
    assert "environment" not in dispatch
    assert "environment" not in recover
    assert "permissions" not in dispatch
    assert "permissions" not in recover

    raw = path.read_text(encoding="utf-8")
    assert base.PRODUCTION_UPDATE_REQUEST in raw
    assert "precios-sps-production-update-request/v1" in raw
    assert "daily_all_productive_retailers" in raw
    assert "production_request_schema_closed_set_mismatch" in raw
    assert "production_request_authorization_window_too_long" in raw
    assert "production_request_authorization_not_current" in raw
    assert "production_request_live_authority_missing" in raw
    assert "production_request_persistence_authority_missing" in raw
    assert "createWorkflowDispatch" in raw
    assert "precios-supermercados-sps-la-colonia-mvp-update.yml" in raw
    assert "ref: 'main'" in raw
    assert "live_read_only_authorized: 'true'" in raw
    assert "reRunWorkflowFailedJobs" in raw
    assert "listWorkflowRuns" in raw
    assert "const maxRunAttempt = 3" in raw
    assert "retryableConclusions = new Set(['failure', 'timed_out'])" in raw
    # Corte diario por workflow_dispatch (Worker 05:17) o schedule (histórico);
    # sin corte hoy, el operador lo arranca (respaldo del disparo externo).
    assert "dailyEvents = new Set(['workflow_dispatch', 'schedule'])" in raw
    assert "run.conclusion !== 'cancelled'" in raw
    assert "daily_recovery_dispatched_missing_run" in raw
    assert raw.count("createWorkflowDispatch") == 2
    assert "branch: 'main'" in raw
    assert "daily_recovery_no_scheduled_run_today" in raw
    assert "daily_recovery_run_still_active" in raw
    assert "daily_recovery_attempt_limit_reached" in raw
    assert "secrets." not in raw
    assert "vars." not in raw
    assert "pull_request:" not in raw
    assert "pull_request_target:" not in raw
    assert "issue_comment:" not in raw
    assert "schedule:" in raw
    assert "id-token" not in raw

    parsed = yaml.load(raw, Loader=yaml.BaseLoader)
    dispatch_checkouts = [
        step
        for step in parsed["jobs"]["dispatch"]["steps"]
        if str(step.get("uses", "")).startswith("actions/checkout@")
    ]
    recover_checkouts = [
        step
        for step in parsed["jobs"]["recover"]["steps"]
        if str(step.get("uses", "")).startswith("actions/checkout@")
    ]
    assert len(dispatch_checkouts) == 1
    assert dispatch_checkouts[0]["with"] == {
        "ref": "${{ github.sha }}",
        "persist-credentials": "false",
    }
    assert recover_checkouts == []
    assert len(parsed["jobs"]["recover"]["steps"]) == 1
    assert str(parsed["jobs"]["recover"]["steps"][0]["uses"]).startswith("actions/github-script@")


def test_safe_analytics_publication_is_trusted_read_only_and_fail_closed() -> None:
    path = base.WORKFLOW_DIR / base.SAFE_ANALYTICS_WORKFLOW
    workflow = base.load_workflow(path)
    assert workflow["permissions"] == {"actions": "read", "contents": "read"}
    assert workflow["concurrency"] == {
        "group": "precios-sps-safe-analytics-publication",
        "cancel-in-progress": "false",
    }
    assert workflow["on"] == {
        "workflow_run": {
            "workflows": ["Precios SPS - Refrescar homologación derivada"],
            "types": ["completed"],
        },
        "workflow_dispatch": "",
        "push": {
            "branches": ["main"],
            "paths": [base.RPI_PUBLICATION_REQUEST],
        },
    }
    workflow_jobs = base.jobs(workflow)
    assert set(workflow_jobs) == {"publish"}
    publish = workflow_jobs["publish"]
    assert publish["timeout-minutes"] == "45"
    assert "permissions" not in publish
    assert "environment" not in publish
    expected_if = (
        "${{ github.repository == 'jchernandez-portfolio/precios-supermercados-sps' && "
        "(github.event_name == 'workflow_dispatch' || "
        "(github.event_name == 'push' && github.ref == 'refs/heads/main') || "
        "(github.event_name == 'workflow_run' && "
        "(github.event.workflow_run.conclusion == 'success' || "
        "github.event.workflow_run.conclusion == 'failure') && "
        "github.event.workflow_run.head_branch == 'main')) }}"
    )
    assert " ".join(str(publish["if"]).split()) == " ".join(expected_if.split())

    raw = path.read_text(encoding="utf-8")
    assert base.RPI_PUBLICATION_REQUEST in raw
    assert "precios-sps-rpi-publication-request/v1" in raw
    assert "publish_safe_rpi" in raw
    assert "rpi_publication_request_schema_closed_set_mismatch" in raw
    assert "rpi_publication_request_scope_invalid" in raw
    assert "rpi_publication_request_read_only_required" in raw
    assert "bootstrap_rpi_consumer_publication" in raw
    assert "operator_requested_republication" in raw
    assert "scripts/exportar_rpi_marts.py" in raw
    assert "scripts/exportar_consumer_catalog.py" in raw
    assert "scripts/exportar_modelo_analitico.py" not in raw
    assert "scripts/generar_descriptores_publicacion_segura.py" not in raw
    assert "scripts/generar_muestra_portafolio_segura.py" in raw
    assert "--consumer-mart" in raw
    assert "portfolio-sample.json" in raw
    assert "--scope la_colonia=la_colonia_sps" in raw
    assert "--scope walmart=walmart_sps" in raw
    assert "--scope colonial=colonial_sps" in raw
    assert "--scope pricesmart=pricesmart_sps" in raw
    assert "--scope comisariato_los_andes=comisariato_los_andes_sps" in raw
    assert "rpi-business-mart/v1" in raw
    assert "rpi-consumer-mart/v2" in raw
    assert "rpi-consumer-catalog-manifest/v3" in raw
    assert "rpi-consumer-catalog/v3" in raw
    assert "rpi-consumer-analysis/v1" in raw
    assert "only_persisted_ready_cross_retailer_identity" in raw
    assert "rpi-marts-manifest/v1" in raw
    assert "precios-sps-safe-portfolio-sample/v1" in raw
    assert "business/fact_price_history.csv" in raw
    assert "business/fact_promotion_analysis.csv" in raw
    assert "files_sha256" in raw
    assert "fail_closed_strong_identity_and_commercial_consistency" in raw
    assert "TURSO_DATABASE_URL: ${{ secrets.TURSO_DATABASE_URL }}" in raw
    assert "TURSO_AUTH_TOKEN: ${{ secrets.TURSO_AUTH_TOKEN }}" in raw
    assert "pull_request:" not in raw
    assert "pull_request_target:" not in raw
    assert "issue_comment:" not in raw
    assert "schedule:" not in raw
    assert "id-token" not in raw
    assert "contents: write" not in raw

    parsed = yaml.load(raw, Loader=yaml.BaseLoader)
    checkout = next(
        step
        for step in parsed["jobs"]["publish"]["steps"]
        if str(step.get("uses", "")).startswith("actions/checkout@")
    )
    assert checkout["with"] == {
        "ref": "${{ github.event_name == 'workflow_run' && github.event.workflow_run.head_sha || github.sha }}",
        "persist-credentials": "false",
    }


def test_controlled_rpi_publication_request_is_closed_and_read_only() -> None:
    request_path = base.REPO_ROOT / base.RPI_PUBLICATION_REQUEST
    request = yaml.safe_load(request_path.read_text(encoding="utf-8"))
    assert request == {
        "schema": "precios-sps-rpi-publication-request/v1",
        "action": "publish_safe_rpi",
        "scope": [
            {"supermarket_id": "la_colonia", "location_id": "la_colonia_sps"},
            {"supermarket_id": "colonial", "location_id": "colonial_sps"},
            {"supermarket_id": "walmart", "location_id": "walmart_sps"},
            {"supermarket_id": "pricesmart", "location_id": "pricesmart_sps"},
            {
                "supermarket_id": "comisariato_los_andes",
                "location_id": "comisariato_los_andes_sps",
            },
        ],
        "read_only": True,
        "reason": "operator_requested_republication",
        "sequence": 8,
    }


def test_portfolio_data_sync_reuses_safe_artifact_without_turso_reads() -> None:
    path = base.WORKFLOW_DIR / base.PORTFOLIO_DATA_SYNC_WORKFLOW
    workflow = base.load_workflow(path)
    assert workflow["permissions"] == {"actions": "read", "contents": "write"}
    assert workflow["concurrency"] == {
        "group": "precios-sps-portfolio-data-sync",
        "cancel-in-progress": "false",
    }
    assert workflow["on"] == {
        "workflow_run": {
            "workflows": ["Precios SPS - Publicar analítica segura"],
            "types": ["completed"],
        }
    }
    workflow_jobs = base.jobs(workflow)
    assert set(workflow_jobs) == {"sync", "cloudflare"}
    sync = workflow_jobs["sync"]
    assert sync["timeout-minutes"] == "10"
    assert "permissions" not in sync
    assert "environment" not in sync
    expected_if = (
        "${{ github.repository == 'jchernandez-portfolio/precios-supermercados-sps' && "
        "github.event.workflow_run.conclusion == 'success' && "
        "github.event.workflow_run.head_branch == 'main' }}"
    )
    assert " ".join(str(sync["if"]).split()) == " ".join(expected_if.split())

    raw = path.read_text(encoding="utf-8")
    assert "actions/download-artifact@3e5f45b2cfb9172054b4087a40e8e0b5a5461e7c" in raw
    assert "run-id: ${{ github.event.workflow_run.id }}" in raw
    assert "safe-analytics-la-colonia-walmart-sps-${{ github.event.workflow_run.id }}" in raw
    assert "only('portfolio-sample.json', 'portfolio_sync_sample')" in raw
    assert "rpi-consumer-mart/v2" in raw
    assert "rpi-consumer-catalog-manifest/v3" in raw
    assert "rpi-consumer-catalog/v3" in raw
    assert "rpi-business-mart/v1" in raw
    assert "rpi-marts-manifest/v1" in raw
    assert "portfolio_sync_hash_mismatch" in raw
    assert 'published="$repository/precios-supermercados-sps/published/rpi"' in raw
    assert '"$published/consumer-mart.json"' in raw
    assert '"$published/manifest.json"' in raw
    assert '"$published/v3/"' in raw
    assert "precios-supermercados-sps/published/rpi/business-mart.json" not in raw
    assert "precios-supermercados-sps/portfolio/sample-data.json" in raw
    assert "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1" in raw
    assert "ref: portfolio-data" in raw
    assert "portfolio_sync_symlink_boundary_invalid" in raw
    assert 'rm -rf "$published/v3"' in raw
    assert 'git -C "$repository" add -A --' in raw
    assert 'git -C "$repository" push origin HEAD:portfolio-data' in raw
    assert "createBlob" not in raw
    assert "createOrUpdateFileContents" not in raw
    assert "portfolio_sync_secret_material_detected" in raw
    assert "TURSO_DATABASE_URL: ${{ secrets." not in raw
    assert "TURSO_AUTH_TOKEN: ${{ secrets." not in raw
    assert "scripts/exportar_modelo_analitico.py" not in raw
    assert "scripts/generar_descriptores_publicacion_segura.py" not in raw
    assert "scripts/exportar_rpi_marts.py" not in raw
    assert "pull_request:" not in raw
    assert "pull_request_target:" not in raw
    assert "issue_comment:" not in raw
    assert "schedule:" not in raw
    assert "id-token" not in raw


def test_turso_weekly_integrity_is_scheduled_read_only_and_owns_full_scans() -> None:
    path = base.WORKFLOW_DIR / base.TURSO_WEEKLY_INTEGRITY_WORKFLOW
    workflow = base.load_workflow(path)
    assert workflow["permissions"] == {"contents": "read"}
    assert workflow["on"] == {
        "schedule": [{"cron": "23 10 * * 0"}],
        "workflow_dispatch": "",
    }
    assert workflow["concurrency"] == {
        "group": "precios-sps-turso-weekly-integrity",
        "cancel-in-progress": "false",
    }
    workflow_jobs = base.jobs(workflow)
    assert set(workflow_jobs) == {"integrity"}
    integrity = workflow_jobs["integrity"]
    assert integrity["if"] == (
        "${{ github.repository == 'jchernandez-portfolio/precios-supermercados-sps' }}"
    )
    assert "permissions" not in integrity
    assert "environment" not in integrity

    raw = path.read_text(encoding="utf-8")
    assert "python scripts/verificar_integridad_turso.py" in raw
    assert "TURSO_DATABASE_URL: ${{ secrets.TURSO_DATABASE_URL }}" in raw
    assert "TURSO_AUTH_TOKEN: ${{ secrets.TURSO_AUTH_TOKEN }}" in raw
    assert "pull_request:" not in raw
    assert "pull_request_target:" not in raw
    assert "id-token" not in raw
    assert "contents: write" not in raw

    # Los recorridos completos de la base ya no corren en el ciclo diario.
    daily_paths = (
        base.WORKFLOW_DIR / base.MVP_UPDATE_WORKFLOW,
        base.WORKFLOW_DIR / base.HOMOLOGATION_REFRESH_WORKFLOW,
    )
    for daily in daily_paths:
        daily_raw = daily.read_text(encoding="utf-8")
        assert "PRAGMA integrity_check" not in daily_raw
        assert "pragma_foreign_key_check" not in daily_raw
        assert "SELECT COUNT(*) FROM price_history" not in daily_raw


def test_pricesmart_specs_weekly_is_authorized_bounded_and_least_privilege() -> None:
    import json

    path = base.WORKFLOW_DIR / base.PRICESMART_SPECS_WORKFLOW
    workflow = base.load_workflow(path)
    assert workflow["permissions"] == {"actions": "read", "contents": "read"}
    triggers = workflow["on"]
    assert set(triggers) == {"schedule", "workflow_dispatch"}
    assert triggers["schedule"] == [{"cron": "37 16 * * 6"}]
    assert triggers["workflow_dispatch"]["inputs"]["force"]["type"] == "boolean"
    assert triggers["workflow_dispatch"]["inputs"]["force"]["default"] == "false"
    assert workflow["concurrency"] == {
        "group": "precios-sps-pricesmart-specs-weekly",
        "cancel-in-progress": "false",
    }
    workflow_jobs = base.jobs(workflow)
    assert set(workflow_jobs) == {"specs"}
    job = workflow_jobs["specs"]
    assert job["if"] == (
        "${{ github.repository == 'jchernandez-portfolio/precios-supermercados-sps' "
        "&& github.ref == 'refs/heads/main' }}"
    )
    assert "permissions" not in job
    assert "environment" not in job
    assert job["timeout-minutes"] == "150"

    raw = path.read_text(encoding="utf-8")
    # Autorización registrada, validada antes de cualquier tráfico.
    assert ".automation/pricesmart-specs-capture-authorization.json" in raw
    assert "load_authorization" in raw
    assert "--live-read-only" in raw
    assert "--delay-seconds 2.0" in raw
    assert "--max-requests 1200" in raw
    assert "--max-items 600" in raw
    # Navegador headless (2026-10-03): versión fijada, transporte explícito.
    assert "python -m pip install --disable-pip-version-check playwright==1.62.0" in raw
    assert "python -m playwright install --with-deps chromium" in raw
    assert "--transport browser" in raw
    # Entrada: sólo el handoff PriceSmart de la última corrida diaria exitosa.
    assert "--workflow precios-supermercados-sps-la-colonia-mvp-update.yml" in raw
    assert "--status success" in raw
    assert '--pattern "daily-acquisition-pricesmart-${run_id}-attempt-*"' in raw
    assert "GH_TOKEN: ${{ github.token }}" in raw
    assert "daily_successful_run_too_old" in raw
    # Persistencia barata y artifact.
    assert "persistir_especificaciones_pricesmart_turso.py state" in raw
    assert "persistir_especificaciones_pricesmart_turso.py apply" in raw
    assert "actions/upload-artifact@" in raw
    # El cron no se cruza con el corte diario ni con la integridad semanal.
    assert "43 7 * * *" not in raw and "23 10 * * 0" not in raw
    for forbidden in (
        "pull_request:", "pull_request_target:", "issue_comment:", "id-token",
        "contents: write", "actions: write", "vars.", "${{ inputs.force }}",
    ):
        assert forbidden not in raw, forbidden

    authorization = json.loads((base.REPO_ROOT / base.PRICESMART_SPECS_AUTHORIZATION).read_text(encoding="utf-8"))
    assert authorization["schema"] == "precios-sps-pricesmart-specs-authorization/v1"
    assert authorization["live_read_only_authorized"] is True
    assert authorization["approved_by"] == "project_owner"
    assert authorization["max_requests_per_run"] >= 1200
    assert authorization["min_delay_seconds"] <= 2.0
    assert authorization["concurrency"] == 1


def test_product_images_weekly_is_authorized_bounded_and_read_only() -> None:
    import json

    path = base.WORKFLOW_DIR / base.PRODUCT_IMAGES_WORKFLOW
    workflow = base.load_workflow(path)
    assert workflow["permissions"] == {"contents": "read"}
    assert set(workflow["on"]) == {"schedule", "workflow_dispatch"}
    assert workflow["on"]["schedule"] == [{"cron": "29 8,20 * * *"}]
    assert workflow["concurrency"] == {"group": "precios-sps-product-images", "cancel-in-progress": "false"}
    job = base.jobs(workflow)["photos"]
    assert set(base.jobs(workflow)) == {"photos"}
    assert job["if"] == (
        "${{ github.repository == 'jchernandez-portfolio/precios-supermercados-sps' "
        "&& github.ref == 'refs/heads/main' }}"
    )
    assert "permissions" not in job and "environment" not in job
    assert job["timeout-minutes"] == "300"
    raw = path.read_text(encoding="utf-8")
    assert "scripts/actualizar_fotos_productos.py" in raw
    assert "--authorization .automation/product-images-capture-authorization.json" in raw
    assert "--max-products 12000" in raw and "--api-delay 1.0" in raw
    assert "--image-delay 0.15" in raw and "--max-image-requests 30000" in raw
    assert "requests==2.34.2 numpy==2.3.3 Pillow==11.3.0" in raw
    assert "actions/upload-artifact@" in raw and "product-images-${{ github.run_id }}" in raw
    assert "43 7 * * *" not in raw and "23 10 * * 0" not in raw and "37 16 * * 6" not in raw
    for forbidden in ("pull_request:", "pull_request_target:", "issue_comment:", "id-token",
                      "contents: write", "actions: write", "vars.", "git push", "R2_"):
        assert forbidden not in raw, forbidden

    authorization = json.loads((base.REPO_ROOT / base.PRODUCT_IMAGES_AUTHORIZATION).read_text(encoding="utf-8"))
    assert authorization["schema"] == "precios-sps-product-images-authorization/v1"
    assert authorization["live_read_only_authorized"] is True
    assert authorization["approved_by"] == "project_owner"
    assert authorization["max_products_per_run"] >= 12000
    assert authorization["max_image_requests_per_run"] >= 30000
    assert authorization["publication_target"] == "r2:super-compras-fotos"
    assert authorization["min_api_delay_seconds"] <= 1.0
    assert authorization["concurrency"] == 1


def test_product_images_sync_uploads_validated_artifact_with_only_bucket_credentials() -> None:
    path = base.WORKFLOW_DIR / base.PRODUCT_IMAGES_SYNC_WORKFLOW
    workflow = base.load_workflow(path)
    assert workflow["permissions"] == {"actions": "read", "contents": "read"}
    assert workflow["on"] == {
        "workflow_run": {"workflows": ["Precios SPS - Fotos de producto"], "types": ["completed"]},
        "workflow_dispatch": {"inputs": {"run_id": {
            "description": "Número de la corrida de 'Precios SPS - Fotos de producto' cuyo artifact se publica",
            "required": "true", "type": "string",
        }}},
    }
    assert workflow["concurrency"] == {"group": "precios-sps-product-images-sync", "cancel-in-progress": "false"}
    sync = base.jobs(workflow)["sync"]
    assert set(base.jobs(workflow)) == {"sync"}
    assert "github.event.workflow_run.conclusion == 'success'" in sync["if"]
    assert "github.event.workflow_run.head_branch == 'main'" in sync["if"]
    assert "github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main'" in sync["if"]
    assert sync["env"] == {"SOURCE_RUN_ID": "${{ github.event.workflow_run.id || inputs.run_id }}"}
    raw = path.read_text(encoding="utf-8")
    assert base.secret_references(path) == R2_SECRETS
    assert "product-images-${{ env.SOURCE_RUN_ID }}" in raw
    assert "run-id: ${{ env.SOURCE_RUN_ID }}" in raw
    # A mano: la corrida indicada se comprueba con la API antes de bajar nada.
    check = next(step for step in base.steps(workflow) if "actions/runs/${SOURCE_RUN_ID}" in str(step.get("run", "")))
    assert check["if"] == "${{ github.event_name == 'workflow_dispatch' }}"
    assert check["env"] == {"GH_TOKEN": "${{ github.token }}"}
    for expected in ('test "$name" = "Precios SPS - Fotos de producto"', 'test "$branch" = "main"', 'test "$conclusion" = "success"'):
        assert expected in check["run"]
    assert "python -m pip install --disable-pip-version-check boto3==1.40.55" in raw
    assert "source/precios-supermercados-sps/scripts/subir_fotos_r2.py" in raw
    # Las llaves sólo existen en el paso que sube.
    upload = next(step for step in base.steps(workflow) if "subir_fotos_r2.py" in str(step.get("run", "")))
    assert set(upload["env"]) >= R2_SECRETS
    others = [step for step in base.steps(workflow) if step is not upload]
    assert not any("secrets." in str(step) for step in others)
    for forbidden in ("TURSO", "pull_request", "id-token", "contents: write", "git push", "actions: write"):
        assert forbidden not in raw, forbidden


def test_pages_publishes_super_compras_from_main_with_only_the_workflow_token() -> None:
    path = base.WORKFLOW_DIR / base.PAGES_WORKFLOW
    workflow = base.load_workflow(path)
    assert workflow["permissions"] == {"contents": "write"}
    assert workflow["on"]["push"]["branches"] == ["main"]
    assert set(workflow["on"]["push"]["paths"]) == {
        "precios-supermercados-sps/super-compras/**",
        "precios-supermercados-sps/scripts/versionar_super_compras.py",
        ".github/workflows/precios-supermercados-sps-pages.yml",
    }
    assert workflow["concurrency"] == {"group": "precios-sps-pages", "cancel-in-progress": "true"}
    publish = base.jobs(workflow)["publish"]
    assert set(base.jobs(workflow)) == {"publish"}
    assert "github.ref == 'refs/heads/main'" in publish["if"]
    assert publish["timeout-minutes"] == "10"
    raw = path.read_text(encoding="utf-8")
    assert base.secret_references(path) == set()
    assert "versionar_super_compras.py --stamp" in raw and "--check" in raw
    assert "HEAD:gh-pages" in raw and "git push -q --force" in raw
    for forbidden in ("TURSO", "pip install", "id-token", "pull_request", "vars.", "actions/deploy-pages",
                      "schedule:", "R2_"):
        assert forbidden not in raw, forbidden


def test_cloudflare_page_only_gives_the_token_to_the_deploy_step() -> None:
    path = base.WORKFLOW_DIR / base.CLOUDFLARE_PAGE_WORKFLOW
    workflow = base.load_workflow(path)
    assert set(base.jobs(workflow)) == {"publish"}
    publish = base.jobs(workflow)["publish"]
    assert "github.ref == 'refs/heads/main'" in publish["if"]
    assert publish["timeout-minutes"] == "10"
    with_secrets = [step["name"] for step in publish["steps"] if "secrets." in str(step)]
    assert with_secrets == ["Publicar en Cloudflare"]
    assert "secrets." not in str({key: value for key, value in publish.items() if key != "steps"})
    raw = path.read_text(encoding="utf-8")
    assert workflow["on"]["push"]["branches"] == ["main"]
    assert "npm ci --ignore-scripts --engine-strict" in raw
    assert "versionar_super_compras.py --stamp" in raw and "--check" in raw
    for forbidden in ("TURSO", "R2_SECRET", "R2_ACCESS", "gh-pages", "git push", "npx --yes", "set -x"):
        assert forbidden not in raw, forbidden


def test_data_sync_launches_the_cloudflare_copy_without_risking_the_official_page() -> None:
    # GitHub no encadena más de 3 workflow_run y la cadena diaria ya los usa: se lanza a mano.
    workflow = base.load_workflow(base.WORKFLOW_DIR / base.PORTFOLIO_DATA_SYNC_WORKFLOW)
    job = base.jobs(workflow)["cloudflare"]
    assert job["needs"] == "sync" and job["continue-on-error"] == "true"
    # Permiso separado: quien escribe los datos no puede lanzar workflows, ni al revés.
    assert job["permissions"] == {"actions": "write"}
    (step,) = job["steps"]
    assert f"workflows/{base.CLOUDFLARE_PAGE_WORKFLOW}/dispatches" in step["run"] and "ref=main" in step["run"]
    assert set(step["env"]) == {"GH_TOKEN"}


def test_archive_evidence_only_uploads_checked_files_to_a_release() -> None:
    import json

    path = base.WORKFLOW_DIR / base.ARCHIVE_EVIDENCE_WORKFLOW
    workflow = base.load_workflow(path)
    assert workflow["permissions"] == {"contents": "write"}
    assert set(workflow["on"]) == {"workflow_dispatch"}
    job = base.jobs(workflow)["archive"]
    assert set(base.jobs(workflow)) == {"archive"}
    assert "github.ref == 'refs/heads/main'" in job["if"]
    raw = path.read_text(encoding="utf-8")
    assert base.secret_references(path) == set()
    assert "reports/evidencia-archivada.json" in raw and "sha256" in raw
    assert 'case "$tag" in evidencia-*)' in raw
    assert "gh release upload" in raw and "git push" not in raw
    for forbidden in ("TURSO", "pip install", "id-token", "pull_request", "vars.", "schedule:", "R2_"):
        assert forbidden not in raw, forbidden
    index = json.loads((base.REPO_ROOT / "precios-supermercados-sps/reports/evidencia-archivada.json").read_text(encoding="utf-8"))
    assert index["schema"] == "precios-sps-evidencia-archivada/v1" and index["release"].startswith("evidencia-")
    for item in index["files"]:
        assert item["path"].startswith("reports/") and ".." not in item["path"]
        assert len(item["sha256"]) == 64 and item["bytes"] > 0
        assert item["asset"] == item["path"][len("reports/"):].replace("/", "__")


def test_data_quality_audit_only_publishes_public_derivations_without_secrets() -> None:
    path = next(item for item in base.WORKFLOWS if item.name == base.DATA_QUALITY_WORKFLOW)
    text = path.read_text(encoding="utf-8")
    assert "secrets." not in text and "TURSO" not in text
    assert "git -C \"$repository\" push origin HEAD:calidad-datos" in text
    assert text.count("push origin") == 1


def test_identity_audit_is_manual_read_only_and_leaves_an_artifact() -> None:
    path = base.WORKFLOW_DIR / base.IDENTITY_AUDIT_WORKFLOW
    workflow = base.load_workflow(path)
    assert workflow["permissions"] == {"contents": "read"}
    assert set(workflow["on"]) == {"workflow_dispatch"}
    job = base.jobs(workflow)["audit"]
    assert set(base.jobs(workflow)) == {"audit"}
    assert "github.ref == 'refs/heads/main'" in job["if"]
    raw = path.read_text(encoding="utf-8")
    assert "python scripts/auditar_identidad_productos.py --output-dir run-artifacts/identidad" in raw
    assert "actions/upload-artifact@" in raw and "identidad-productos-${{ github.run_id }}" in raw
    for forbidden in ("contents: write", "git push", "--apply", "pull_request", "schedule:", "id-token"):
        assert forbidden not in raw, forbidden
    assert "python scripts/medir_reglas_identidad.py --output-dir run-artifacts/identidad/reglas --pr-b" in raw
    # El PR B se mide en el mismo paso (sin otra lectura de Turso) y nunca cambia el motor.
    assert "medir_pr_b.py" not in raw and "inputs." not in raw
    pr_b = (base.REPO_ROOT / "precios-supermercados-sps" / "scripts" / "medir_pr_b.py").read_text(encoding="utf-8")
    for statement in ("INSERT INTO", "UPDATE ", "DELETE FROM", "DROP TABLE", "CREATE TABLE", "ALTER TABLE",
                      "REPLACE INTO", "TURSO"):
        assert statement not in pr_b.upper(), statement
    assert ".query(" not in pr_b  # no consulta la base: recibe los grupos ya leídos
    # Las llaves de Turso sólo existen en los dos pasos de sólo lectura.
    names = ("auditar_identidad_productos.py", "medir_reglas_identidad.py")
    readers = [step for step in base.steps(workflow) if any(name in str(step.get("run", "")) for name in names)]
    assert len(readers) == 2
    for run in readers:
        assert set(run["env"]) == {"TURSO_DATABASE_URL", "TURSO_AUTH_TOKEN"}
    others = [step for step in base.steps(workflow) if all(step is not run for run in readers)]
    assert not any("secrets." in str(step) for step in others)
    for name in names:
        script = (base.REPO_ROOT / "precios-supermercados-sps" / "scripts" / name).read_text(encoding="utf-8")
        for statement in ("INSERT INTO", "UPDATE ", "DELETE FROM", "DROP TABLE", "CREATE TABLE", "ALTER TABLE",
                          "REPLACE INTO"):
            assert statement not in script.upper(), (name, statement)


def test_verified_products_workflow_is_owner_only_and_keeps_the_file_private() -> None:
    path = base.WORKFLOW_DIR / base.VERIFIED_PRODUCTS_WORKFLOW
    workflow = base.load_workflow(path)
    job = base.jobs(workflow)["save"]
    assert "github.ref == 'refs/heads/main'" in job["if"]
    assert "(github.actor == 'Jchernand3z19' || github.actor == 'novawebstudio-HN')" in job["if"]
    assert job["if"].count("github.actor ==") == 2
    steps = base.steps(workflow)
    # El repo es público: el archivo no sale como artifact ni se imprime, y sólo se acepta un borrador.
    assert "upload-artifact" not in str(steps)
    (download,) = [step for step in steps if "GH_TOKEN" in str(step.get("env", {}))]
    assert "select(.draft and" in download["run"] and "TURSO" not in str(download["env"])
    (save,) = [step for step in steps if "TURSO_AUTH_TOKEN" in str(step.get("env", {}))]
    assert "guardar_productos_verificados.py --turso" in save["run"] and "--sha256" in save["run"]
    assert all("inputs." not in str(step.get("run", "")) for step in steps)
    assert 'if [ "$GUARDAR" = "true" ]; then extra+=(--apply); fi' in save["run"]


def test_size_decisions_workflow_is_owner_only_and_never_inlines_the_payload() -> None:
    path = base.WORKFLOW_DIR / base.SIZE_DECISIONS_WORKFLOW
    workflow = base.load_workflow(path)
    job = base.jobs(workflow)["apply"]
    assert "github.ref == 'refs/heads/main'" in job["if"]
    # Sólo las cuentas del dueño (personal y la de la organización) pueden guardar decisiones.
    assert "(github.actor == 'Jchernand3z19' || github.actor == 'novawebstudio-HN')" in job["if"]
    assert job["if"].count("github.actor ==") == 2
    assert job["env"]["DECISIONS_JSON"] == "${{ inputs.decisions }}"
    for step in base.steps(workflow):
        # El JSON del panel sólo entra por variable de entorno, nunca en el comando.
        assert "inputs." not in str(step.get("run", "")), step.get("name")
        if "TURSO_AUTH_TOKEN" in str(step.get("env", {})):
            assert "aplicar_decisiones_tamano.py" in str(step["run"])
    raw = path.read_text(encoding="utf-8")
    assert "gh workflow run precios-supermercados-sps-homologation-refresh.yml" in raw
    # Un refresco lanzado con el token del workflow no dispara workflow_run: la cola se
    # regenera directo (sin IA) para que lo decidido salga del panel en minutos.
    queue = next(step for step in base.steps(workflow) if "size-queue.yml" in str(step.get("run", "")))
    assert "gh workflow run precios-supermercados-sps-size-queue.yml" in queue["run"]
    assert "-f ia_minutos=0 -f web_max=0" in queue["run"] and "TURSO" not in str(queue.get("env", {}))
    assert queue["env"] == {"GH_TOKEN": "${{ github.token }}"}
    # Fuente: lista cerrada; claude_sesion sólo como motor aprobado por el dueño.
    fuente = workflow["on"]["workflow_dispatch"]["inputs"]["fuente"]
    assert fuente["type"] == "choice" and fuente["options"] == ["panel", "claude_sesion"]
    assert job["env"]["FUENTE"] == "${{ inputs.fuente || 'panel' }}"
    save = next(step for step in base.steps(workflow) if "aplicar_decisiones_tamano.py" in str(step.get("run", "")))
    assert '--engine claude_sesion --approved-by "$DECIDED_BY"' in save["run"]
    assert "fuente_invalida" in save["run"] and "claude_auto" not in raw and "gemini_auto" not in raw


AI_STEPS = ["Lectura de fotos con IA (Claude)", "Búsqueda por GTIN y auto-resolución"]


SHEETS_STEP = "Fichas de producto con Claude (prueba)"


@pytest.mark.parametrize(("secret", "steps"), [
    ("ANTHROPIC_API_KEY", {AI_STEPS[0]: "sugerir_tamanos_ia.py", SHEETS_STEP: "fichas_producto_web.py"}),
    ("GEMINI_API_KEY", {AI_STEPS[1]: "buscar_tamanos_web.py"}),
])
def test_size_queue_gives_each_ai_key_only_to_its_steps(secret: str, steps: dict[str, str]) -> None:
    path = base.WORKFLOW_DIR / base.SIZE_QUEUE_WORKFLOW
    workflow = base.load_workflow(path)
    raw = path.read_text(encoding="utf-8")
    with_key = [step for step in base.steps(workflow) if secret in str(step.get("env", {}))]
    assert sorted(step["name"] for step in with_key) == sorted(steps)
    for step in with_key:
        assert step["env"][secret] == f"${{{{ secrets.{secret} }}}}"
        assert steps[step["name"]] in step["run"] and "inputs." not in step["run"]
        assert step["continue-on-error"] == "true"  # sin IA la cola se publica igual
        assert "TURSO" not in str(step.get("env", {}))
    assert f"secrets.{secret}" not in raw.split("Lectura de fotos con IA")[0]


def test_product_sheet_test_never_writes_decisions() -> None:
    workflow = base.load_workflow(base.WORKFLOW_DIR / base.SIZE_QUEUE_WORKFLOW)
    inputs = workflow["on"]["workflow_dispatch"]["inputs"]
    assert inputs["fichas_gtin"]["default"] == ""
    names = [step["name"] for step in base.steps(workflow)]
    sheets = next(step for step in base.steps(workflow) if step["name"] == SHEETS_STEP)
    assert names.index(SHEETS_STEP) < names.index("Guardar decisiones automáticas de la IA")
    assert sheets["env"]["FICHAS_GTIN"] == "${{ inputs.fichas_gtin || '' }}"
    assert "fichas_gtin_invalido" in sheets["run"] and "--output /tmp/cola/fichas-prueba.json" in sheets["run"]
    assert "aplicar_decisiones_tamano.py" not in sheets["run"] and "auto-decisiones" not in sheets["run"]


def test_size_queue_reads_no_new_photos_unless_asked() -> None:
    workflow = base.load_workflow(base.WORKFLOW_DIR / base.SIZE_QUEUE_WORKFLOW)
    inputs = workflow["on"]["workflow_dispatch"]["inputs"]
    assert inputs["ia_minutos"]["default"] == "0"
    photos = next(step for step in base.steps(workflow) if step["name"] == AI_STEPS[0])
    assert photos["env"]["IA_MINUTOS"] == "${{ inputs.ia_minutos || '0' }}"
    assert '--claude-max "$CLAUDE_MAX"' in photos["run"]
    install = next(step for step in base.steps(workflow) if step["name"] == "Instalar dependencias fijadas")
    assert "anthropic==2.4.0" in install["run"]  # SDK oficial, versión fija


def test_size_queue_web_resolution_reads_only_the_queue_and_saves_before_publishing() -> None:
    workflow = base.load_workflow(base.WORKFLOW_DIR / base.SIZE_QUEUE_WORKFLOW)
    inputs = workflow["on"]["workflow_dispatch"]["inputs"]
    assert inputs["web_max"]["default"] == "40" and inputs["web_primero"]["default"] == ""
    assert inputs["web_auditar"]["default"] == "20"
    names = [step["name"] for step in base.steps(workflow)]
    search = next(step for step in base.steps(workflow) if step["name"] == AI_STEPS[1])
    assert names.index(AI_STEPS[0]) < names.index(AI_STEPS[1]) < names.index("Guardar decisiones automáticas de la IA") \
        < names.index("Publicar en un solo commit y push")
    assert search["env"]["WEB_MAX"] == "${{ inputs.web_max || '40' }}"
    assert '--provider "$WEB_PROVEEDOR"' in search["run"] and "--queue /tmp/cola/cola.json" in search["run"]
    assert inputs["web_proveedor"]["default"] == "off" and inputs["web_proveedor"]["options"] == ["off", "gemini"]
    assert "web_proveedor_invalido" in search["run"]
    assert '--max "$WEB_MAX" --audit-max "$WEB_AUDITAR"' in search["run"]
    assert "--auto-out /tmp/cola/auto-decisiones-web.json" in search["run"]
    assert 'if [ "$WEB_MAX" -gt 300 ]; then WEB_MAX=300; fi' in search["run"]
    assert "web_primero_invalido" in search["run"] and "web_cache_symlink_invalid" in search["run"]
    assert "aplicar_decisiones_tamano.py" not in search["run"]
    publish = next(step for step in base.steps(workflow) if step["name"] == "Publicar en un solo commit y push")
    assert "for name in cola.json ia-tamanos.json web-tamanos.json fichas-prueba.json; do" in publish["run"]


def test_size_queue_saves_ai_decisions_only_as_the_engine() -> None:
    path = base.WORKFLOW_DIR / base.SIZE_QUEUE_WORKFLOW
    workflow = base.load_workflow(path)
    with_turso = {step["name"]: step for step in base.steps(workflow) if "TURSO_AUTH_TOKEN" in str(step.get("env", {}))}
    assert set(with_turso) == {"Calcular cola (sólo lectura)", "Guardar decisiones automáticas de la IA"}
    save = with_turso["Guardar decisiones automáticas de la IA"]
    assert "claude_auto:auto-decisiones-claude.json" in save["run"] and '--engine "$engine"' in save["run"]
    assert '"gemini_auto:auto-decisiones-web-gemini.json"' in save["run"]
    assert '"claude_auto:auto-decisiones-web-claude.json"' in save["run"]
    assert '"off_auto:auto-decisiones-web-off.json"' in save["run"]
    assert "--actor" not in save["run"] and "inputs." not in save["run"]
    assert "ANTHROPIC_API_KEY" not in str(save.get("env", {})) and "GEMINI_API_KEY" not in str(save.get("env", {}))


def test_official_data_workflow_installs_its_pinned_dependency() -> None:
    """La primera corrida falló sin PyYAML: los módulos del proyecto lo importan."""
    steps = base.steps(base.load_workflow(base.WORKFLOW_DIR / base.OFFICIAL_DATA_WORKFLOW))
    commands = [str(step.get("run", "")) for step in steps]
    install = next(i for i, command in enumerate(commands) if "pip install" in command)
    script = next(i for i, command in enumerate(commands) if "datos_oficiales_gtin.py" in command)
    requirements = (Path(__file__).resolve().parents[1] / "requirements.txt").read_text(encoding="utf-8").split()
    pinned = next(line for line in requirements if line.startswith("PyYAML=="))
    assert install < script
    assert pinned in commands[install]
