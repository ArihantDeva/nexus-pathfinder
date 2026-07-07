from __future__ import annotations

import asyncio
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, StreamingResponse

from app.core.config import settings
from app.models import SimulationStartRequest, SimulationStartResponse
from app.repository import SimulationRepository
from app.services.manifest import ManifestService
from app.services.simulation import SimulationService

repository = SimulationRepository()
simulation_service = SimulationService(repository)
manifest_service = ManifestService(repository)

app = FastAPI(title="Nexus-SCM API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _model_json(model) -> str:
    return model.model_dump_json()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "mode": settings.ai_mode}


@app.get("/api/scenarios/default")
def default_scenario():
    return simulation_service.get_scenario()


@app.get("/api/shipments")
def shipments():
    return simulation_service.get_scenario().shipments


@app.get("/api/incidents")
def incidents():
    return [simulation_service.get_scenario().incident]


@app.post("/api/simulations", response_model=SimulationStartResponse)
def start_simulation(request: SimulationStartRequest = SimulationStartRequest()):
    try:
        run = simulation_service.start_simulation(request.scenario_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return SimulationStartResponse(run_id=run.run_id, status=run.status, message="Suez disruption simulation started")


@app.get("/api/simulations/{run_id}")
def get_simulation(run_id: str):
    try:
        return simulation_service.get_run(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Simulation run not found") from exc


@app.get("/api/simulations/{run_id}/plan")
def get_plan(run_id: str):
    run = get_simulation(run_id)
    if run.mitigation_plan is None:
        raise HTTPException(status_code=404, detail="Plan not ready")
    return run.mitigation_plan


@app.post("/api/simulations/{run_id}/approve")
def approve(run_id: str):
    try:
        return simulation_service.approve(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Simulation run not found") from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.get("/api/documents/{run_id}/manifest.pdf")
def manifest(run_id: str):
    try:
        pdf = manifest_service.generate_manifest(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Simulation run not found") from exc
    return Response(content=pdf, media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="{run_id}-manifest.pdf"'})


@app.get("/api/simulations/{run_id}/events")
async def events(run_id: str):
    try:
        run = simulation_service.get_run(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Simulation run not found") from exc

    async def stream():
        delay = max(settings.simulation_event_delay_ms, 0) / 1000
        for event in run.events:
            yield f"event: agent_event\ndata: {event.model_dump_json()}\n\n"
            if delay:
                await asyncio.sleep(delay)
        if run.mitigation_plan:
            yield f"event: plan_ready\ndata: {run.mitigation_plan.model_dump_json()}\n\n"
        yield f"event: run_complete\ndata: {run.model_dump_json()}\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream")
