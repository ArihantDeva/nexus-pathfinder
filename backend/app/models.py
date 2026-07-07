from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field

RunStatus = Literal["calm", "disrupted", "processing", "plan_ready", "approved"]
IncidentStatus = Literal["monitoring", "disrupted", "processing", "resolved", "approved"]
RouteTarget = Literal["local_llama_3_8b_mock", "fireworks_llama_3_3_70b_mock"]


class Coordinate(BaseModel):
    lat: float
    lng: float


class GeoFence(BaseModel):
    center: Coordinate
    radius_km: float
    label: str


class RouteLeg(BaseModel):
    name: str
    coordinates: list[Coordinate]


class RouteOption(BaseModel):
    route_id: str
    label: str
    legs: list[RouteLeg]
    eta_delta_hours: int
    cost_delta_usd: int
    status: Literal["baseline", "rejected", "approved"]
    rejection_reason: str | None = None


class Shipment(BaseModel):
    shipment_id: str
    vessel: str
    cargo: str
    hs_code: str
    origin: str
    destination: str
    status: str
    downtime_penalty_per_day_usd: int
    idle_exposure_usd: int
    current_position: Coordinate
    original_route: RouteOption
    approved_route: RouteOption | None = None


class Incident(BaseModel):
    event_id: str
    incident_type: str
    label: str
    severity: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    status: IncidentStatus
    geofence: GeoFence
    summary: str


class Supplier(BaseModel):
    supplier_id: str
    name: str
    location: str
    country: str
    status: Literal["candidate", "rejected", "approved", "backup"]
    lead_time_hours: int
    cost_delta_usd: int
    risk: str
    reason: str


class ComplianceResult(BaseModel):
    status: Literal["PASS", "FAIL", "WARN"]
    checks: list[str]
    summary: str


class TokenRouteDecision(BaseModel):
    task_type: str
    score: float
    route_target: RouteTarget
    model_label: str
    estimated_tokens: int
    avoided_tokens: int
    estimated_cost_usd: float
    reason: str


class AgentEvent(BaseModel):
    id: str
    run_id: str
    sequence: int
    timestamp: str
    agent: str
    event_type: str
    status: Literal["info", "working", "rejected", "approved", "complete"]
    message: str
    token_route: TokenRouteDecision | None = None


class MitigationPlan(BaseModel):
    plan_id: str
    iteration: int
    selected_supplier: Supplier
    selected_route: RouteOption
    rejected_routes: list[RouteOption]
    candidate_suppliers: list[Supplier]
    compliance: ComplianceResult
    eta_impact_hours: int
    cost_impact_usd: int
    avoided_loss_usd: int
    recommendation: str
    approved: bool = False
    warning: str | None = None


class Scenario(BaseModel):
    scenario_id: str
    name: str
    shipments: list[Shipment]
    incident: Incident
    candidate_suppliers: list[Supplier]
    route_attempts: list[RouteOption]


class SimulationRun(BaseModel):
    run_id: str
    scenario_id: str
    status: RunStatus
    incident: Incident
    shipments: list[Shipment]
    events: list[AgentEvent] = Field(default_factory=list)
    mitigation_plan: MitigationPlan | None = None


class SimulationStartRequest(BaseModel):
    scenario_id: str = "suez_collapse_2026"


class SimulationStartResponse(BaseModel):
    run_id: str
    status: RunStatus
    message: str
