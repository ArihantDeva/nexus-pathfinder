from __future__ import annotations

from copy import deepcopy
from threading import Lock
from app.models import Coordinate, GeoFence, Incident, RouteLeg, RouteOption, Scenario, Shipment, Supplier, SimulationRun


def _coords(points: list[tuple[float, float]]) -> list[Coordinate]:
    return [Coordinate(lat=lat, lng=lng) for lat, lng in points]


def build_default_scenario() -> Scenario:
    original_route = RouteOption(
        route_id="route-original-suez",
        label="Kaohsiung -> Singapore -> Suez Canal -> Rotterdam -> Hamburg",
        status="baseline",
        eta_delta_hours=0,
        cost_delta_usd=0,
        legs=[RouteLeg(name="Original Suez corridor", coordinates=_coords([
            (22.6273, 120.3014), (1.3521, 103.8198), (12.0, 80.0), (30.0444, 32.5498), (51.9244, 4.4777), (53.5511, 9.9937)
        ]))],
    )
    approved_route = RouteOption(
        route_id="route-my-sg-cape-hamburg",
        label="Penang -> Singapore -> Cape Town -> Gibraltar -> Hamburg",
        status="approved",
        eta_delta_hours=38,
        cost_delta_usd=418000,
        legs=[RouteLeg(name="Approved Cape of Good Hope route", coordinates=_coords([
            (5.4141, 100.3288), (1.3521, 103.8198), (-33.9249, 18.4241), (36.1408, -5.3536), (53.5511, 9.9937)
        ]))],
    )
    rejected_suez = original_route.model_copy(update={"status": "rejected", "rejection_reason": "Geofence intersects the closed Suez Canal corridor."})
    texas = RouteOption(
        route_id="route-us-air-sea",
        label="Austin air bridge -> Newark -> Hamburg",
        status="rejected",
        eta_delta_hours=18,
        cost_delta_usd=920000,
        rejection_reason="Quota exposure and cost breach exceed emergency approval threshold.",
        legs=[RouteLeg(name="Texas expedited route", coordinates=_coords([(30.2672, -97.7431), (40.7357, -74.1724), (53.5511, 9.9937)]))],
    )
    china_hub = RouteOption(
        route_id="route-my-cn-hub",
        label="Penang -> Shenzhen hub -> Hamburg",
        status="rejected",
        eta_delta_hours=44,
        cost_delta_usd=360000,
        rejection_reason="Compliance check failed due transshipment documentation risk.",
        legs=[RouteLeg(name="Malaysia via China hub", coordinates=_coords([(5.4141, 100.3288), (22.5431, 114.0579), (53.5511, 9.9937)]))],
    )
    suppliers = [
        Supplier(supplier_id="SUP-MY-017", name="Penang Precision Micro", location="Penang", country="Malaysia", status="approved", lead_time_hours=20, cost_delta_usd=225000, risk="Low", reason="Approved emergency supplier with export paperwork ready."),
        Supplier(supplier_id="SUP-US-044", name="Lone Star Components", location="Austin", country="United States", status="rejected", lead_time_hours=14, cost_delta_usd=510000, risk="High", reason="Import quota and premium freight risk are too high."),
        Supplier(supplier_id="SUP-VN-233", name="Saigon Integrated Circuits", location="Ho Chi Minh City", country="Vietnam", status="backup", lead_time_hours=34, cost_delta_usd=280000, risk="Medium", reason="Viable backup but slower than Penang replacement."),
    ]
    return Scenario(
        scenario_id="suez_collapse_2026",
        name="Suez Collapse 2026",
        shipments=[Shipment(
            shipment_id="SHP-TW-802",
            vessel="MV Meridian Link",
            cargo="Industrial microchip assemblies",
            hs_code="8542.31",
            origin="Kaohsiung",
            destination="Hamburg",
            status="on_time",
            downtime_penalty_per_day_usd=2700000,
            idle_exposure_usd=5400000,
            current_position=Coordinate(lat=10.5, lng=79.2),
            original_route=original_route,
            approved_route=approved_route,
        )],
        incident=Incident(
            event_id="EVT-SUEZ-908",
            incident_type="Canal Closure",
            label="Suez Canal crane collapse and strike",
            severity="CRITICAL",
            status="monitoring",
            geofence=GeoFence(center=Coordinate(lat=30.0444, lng=32.5498), radius_km=150, label="Suez Canal hazard geofence"),
            summary="A crane collapse and port strike have closed the Suez corridor for emergency traffic.",
        ),
        candidate_suppliers=suppliers,
        route_attempts=[rejected_suez, texas, china_hub, approved_route],
    )


class SimulationRepository:
    def __init__(self) -> None:
        self._scenario = build_default_scenario()
        self._runs: dict[str, SimulationRun] = {}
        self._lock = Lock()

    def get_default_scenario(self) -> Scenario:
        return deepcopy(self._scenario)

    def save_run(self, run: SimulationRun) -> SimulationRun:
        with self._lock:
            self._runs[run.run_id] = deepcopy(run)
        return run

    def get_run(self, run_id: str) -> SimulationRun:
        with self._lock:
            if run_id not in self._runs:
                raise KeyError(run_id)
            return deepcopy(self._runs[run_id])

    def update_run(self, run: SimulationRun) -> SimulationRun:
        return self.save_run(run)
