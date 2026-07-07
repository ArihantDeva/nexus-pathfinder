import type { MitigationPlan, Scenario, SimulationRun, SimulationStartResponse } from './types';

export const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? 'http://localhost:8000';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) }
  });
  if (!response.ok) {
    throw new Error(`${response.status} ${response.statusText}`);
  }
  return response.json() as Promise<T>;
}

export function getDefaultScenario(): Promise<Scenario> {
  return request<Scenario>('/api/scenarios/default');
}

export function startSimulation(scenarioId = 'suez_collapse_2026'): Promise<SimulationStartResponse> {
  return request<SimulationStartResponse>('/api/simulations', {
    method: 'POST',
    body: JSON.stringify({ scenario_id: scenarioId })
  });
}

export function getSimulation(runId: string): Promise<SimulationRun> {
  return request<SimulationRun>(`/api/simulations/${runId}`);
}

export function getPlan(runId: string): Promise<MitigationPlan> {
  return request<MitigationPlan>(`/api/simulations/${runId}/plan`);
}

export function approveSimulation(runId: string): Promise<SimulationRun> {
  return request<SimulationRun>(`/api/simulations/${runId}/approve`, { method: 'POST' });
}

export function manifestUrl(runId: string): string {
  return `${API_BASE}/api/documents/${runId}/manifest.pdf`;
}
