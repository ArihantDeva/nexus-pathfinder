from io import BytesIO

from app.repository import SimulationRepository
from app.services.manifest import ManifestService
from app.services.simulation import SimulationService
from app.services.token_router import TokenRouter


def test_token_router_local_and_remote_routes():
    router = TokenRouter()

    local = router.classify("telemetry_ingest", sensitivity=0.2, abstraction=0.2, tokens=420)
    remote = router.classify("compliance_risk_summary", sensitivity=0.8, abstraction=0.7, tokens=1400)

    assert local.route_target == "local_llama_3_8b_mock"
    assert remote.route_target == "fireworks_llama_3_3_70b_mock"
    assert local.score < 0.65 <= remote.score
    assert local.estimated_cost_usd == 0
    assert remote.estimated_cost_usd > 0
    assert local.reason
    assert remote.reason


def test_geofence_impact_detects_suez_route():
    service = SimulationService(SimulationRepository())
    scenario = service.get_scenario()
    impacted = service.detect_impacted_shipments(scenario)

    assert [shipment.shipment_id for shipment in impacted] == ["SHP-TW-802"]


def test_workflow_rejects_then_approves_before_five_iterations():
    service = SimulationService(SimulationRepository())
    run = service.start_simulation("suez_collapse_2026")

    assert run.status == "plan_ready"
    assert run.incident.status == "resolved"
    assert len(run.events) >= 10
    assert any(event.event_type == "plan_rejected" for event in run.events)
    assert any(event.event_type == "plan_approved" for event in run.events)
    assert run.mitigation_plan is not None
    assert run.mitigation_plan.selected_supplier.supplier_id == "SUP-MY-017"
    assert run.mitigation_plan.iteration <= 5
    assert {event.token_route.route_target for event in run.events if event.token_route} >= {
        "local_llama_3_8b_mock",
        "fireworks_llama_3_3_70b_mock",
    }


def test_manifest_pdf_is_valid_and_nonempty():
    repository = SimulationRepository()
    service = SimulationService(repository)
    run = service.start_simulation("suez_collapse_2026")

    pdf = ManifestService(repository).generate_manifest(run.run_id)

    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 1000
    assert b"Bill of Lading" in pdf or BytesIO(pdf).getbuffer().nbytes > 1000


def test_approval_updates_run_state():
    repository = SimulationRepository()
    service = SimulationService(repository)
    run = service.start_simulation("suez_collapse_2026")

    approved = service.approve(run.run_id)

    assert approved.status == "approved"
    assert approved.incident.status == "approved"
    assert approved.mitigation_plan.approved is True
