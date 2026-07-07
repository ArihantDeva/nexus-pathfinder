from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from app.models import AgentEvent, ComplianceResult, MitigationPlan, Scenario, Shipment, SimulationRun
from app.repository import SimulationRepository
from app.services.impact import route_intersects_geofence
from app.services.token_router import TokenRouter


class SimulationService:
    def __init__(self, repository: SimulationRepository) -> None:
        self.repository = repository
        self.router = TokenRouter()

    def get_scenario(self) -> Scenario:
        return self.repository.get_default_scenario()

    def detect_impacted_shipments(self, scenario: Scenario) -> list[Shipment]:
        return [shipment for shipment in scenario.shipments if route_intersects_geofence(shipment, scenario.incident.geofence)]

    def start_simulation(self, scenario_id: str = "suez_collapse_2026") -> SimulationRun:
        if scenario_id != "suez_collapse_2026":
            raise ValueError("Only the deterministic suez_collapse_2026 scenario is available")
        scenario = self.get_scenario()
        run_id = f"run-{uuid4().hex[:10]}"
        incident = scenario.incident.model_copy(update={"status": "processing"})
        shipments = [shipment.model_copy(update={"status": "impacted"}) for shipment in scenario.shipments]
        events: list[AgentEvent] = []

        def add(agent: str, event_type: str, status: str, message: str, route=None) -> None:
            events.append(AgentEvent(
                id=f"evt-{len(events)+1:03d}",
                run_id=run_id,
                sequence=len(events) + 1,
                timestamp=datetime.now(timezone.utc).isoformat(),
                agent=agent,
                event_type=event_type,
                status=status,
                message=message,
                token_route=route,
            ))

        add("Scenario Monitor", "incident_detected", "working", "Critical Suez Canal disruption detected for EVT-SUEZ-908.", self.router.classify("telemetry_parsing", 0.2, 0.25, 420))
        impacted = self.detect_impacted_shipments(scenario)
        add("Impact Agent", "shipment_impacted", "working", f"{len(impacted)} shipment intersects the Suez hazard geofence.", self.router.classify("geofence_intersection", 0.35, 0.45, 650))
        add("Token Router", "route_decision", "info", "Local model selected for deterministic telemetry and geofence checks.", self.router.classify("telemetry_geofence_batch", 0.25, 0.35, 900))
        add("Procurement Agent", "supplier_shortlist", "working", "Shortlisted Malaysia, Texas, and Vietnam supplier options.", self.router.classify("supplier_shortlist", 0.55, 0.62, 1100))
        add("Risk Agent", "route_decision", "info", "Remote model selected for compliance and risk summary tasks.", self.router.classify("compliance_risk_summary", 0.8, 0.7, 1400))

        rejected = []
        approved_route = None
        iteration = 0
        for route in scenario.route_attempts:
            iteration += 1
            if route.status == "approved":
                approved_route = route
                add("Routing Agent", "plan_approved", "approved", f"Iteration {iteration}: approved {route.label}.", self.router.classify("final_plan_validation", 0.7, 0.72, 1250))
                break
            rejected.append(route)
            add("Routing Agent", "plan_rejected", "rejected", f"Iteration {iteration}: rejected {route.label} - {route.rejection_reason}", self.router.classify("route_viability_check", 0.5, 0.58, 850))

        if approved_route is None:
            approved_route = scenario.route_attempts[-1]
            warning = "No fully compliant route passed before max iteration; returning best alternative."
        else:
            warning = None

        selected_supplier = next(supplier for supplier in scenario.candidate_suppliers if supplier.supplier_id == "SUP-MY-017")
        compliance = ComplianceResult(
            status="PASS",
            checks=["Denied party screening clear", "HS 8542.31 documents complete", "Suez geofence avoided", "Emergency sourcing policy satisfied"],
            summary="Replacement supplier and Cape route satisfy compliance constraints.",
        )
        plan = MitigationPlan(
            plan_id=f"plan-{run_id}",
            iteration=iteration,
            selected_supplier=selected_supplier,
            selected_route=approved_route,
            rejected_routes=rejected,
            candidate_suppliers=scenario.candidate_suppliers,
            compliance=compliance,
            eta_impact_hours=38,
            cost_impact_usd=418000,
            avoided_loss_usd=4982000,
            recommendation="Approve Penang supplier substitution and reroute via Singapore, Cape Town, Gibraltar, and Hamburg.",
            warning=warning,
        )
        add("Finance Agent", "financial_impact", "complete", "Avoided loss calculated at $4,982,000 after incremental reroute cost.", self.router.classify("financial_impact", 0.45, 0.55, 760))
        add("Compliance Agent", "compliance_pass", "complete", "Compliance result PASS for supplier SUP-MY-017 and approved Cape route.", self.router.classify("trade_compliance_summary", 0.82, 0.8, 1600))
        add("Manifest Agent", "manifest_ready", "complete", "Bill of Lading manifest can be generated for the mitigation run.", self.router.classify("document_formatting", 0.28, 0.3, 520))
        add("Coordinator", "run_complete", "complete", "Mitigation blueprint is ready for operator approval.", self.router.classify("executive_recommendation", 0.65, 0.72, 950))

        resolved_incident = incident.model_copy(update={"status": "resolved"})
        run = SimulationRun(run_id=run_id, scenario_id=scenario.scenario_id, status="plan_ready", incident=resolved_incident, shipments=shipments, events=events, mitigation_plan=plan)
        return self.repository.save_run(run)

    def get_run(self, run_id: str) -> SimulationRun:
        return self.repository.get_run(run_id)

    def approve(self, run_id: str) -> SimulationRun:
        run = self.repository.get_run(run_id)
        if run.mitigation_plan is None:
            raise ValueError("Simulation run has no mitigation plan")
        run.mitigation_plan.approved = True
        run.status = "approved"
        run.incident.status = "approved"
        run.shipments = [shipment.model_copy(update={"status": "approved", "approved_route": run.mitigation_plan.selected_route}) for shipment in run.shipments]
        return self.repository.update_run(run)
