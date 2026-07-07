'use client';

import { useEffect, useMemo, useState } from 'react';
import { AlertTriangle, CheckCircle2, RadioTower } from 'lucide-react';
import { API_BASE, approveSimulation, getDefaultScenario, startSimulation } from '@/lib/api';
import type { AgentEvent, MitigationPlan, Scenario } from '@/lib/types';
import { OperationsMap } from '@/components/OperationsMap';
import { AgentConsole } from '@/components/AgentConsole';
import { Blueprint } from '@/components/Blueprint';

type UiState = 'idle' | 'disrupted' | 'processing' | 'resolved' | 'approved';

export default function Home() {
  const [scenario, setScenario] = useState<Scenario | null>(null);
  const [state, setState] = useState<UiState>('idle');
  const [runId, setRunId] = useState<string | null>(null);
  const [events, setEvents] = useState<AgentEvent[]>([]);
  const [plan, setPlan] = useState<MitigationPlan | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getDefaultScenario().then(setScenario).catch((err: Error) => setError(err.message));
  }, []);

  const tokenStats = useMemo(() => {
    return events.reduce((acc, event) => {
      if (event.token_route) {
        acc.tokens += event.token_route.estimated_tokens;
        acc.avoided += event.token_route.avoided_tokens;
        acc.cost += event.token_route.estimated_cost_usd;
      }
      return acc;
    }, { tokens: 0, avoided: 0, cost: 0 });
  }, [events]);

  async function simulate() {
    setError(null);
    setState('disrupted');
    setEvents([]);
    setPlan(null);
    try {
      const started = await startSimulation();
      setRunId(started.run_id);
      setState('processing');
      const source = new EventSource(`${API_BASE}/api/simulations/${started.run_id}/events`);
      source.addEventListener('agent_event', (message) => {
        const event = JSON.parse((message as MessageEvent).data) as AgentEvent;
        setEvents((current) => [...current, event]);
      });
      source.addEventListener('plan_ready', (message) => {
        setPlan(JSON.parse((message as MessageEvent).data) as MitigationPlan);
        setState('resolved');
      });
      source.addEventListener('run_complete', () => {
        setState('resolved');
        source.close();
      });
      source.onerror = () => {
        source.close();
      };
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown simulation error');
      setState('idle');
    }
  }

  async function approve() {
    if (!runId) return;
    const approvedRun = await approveSimulation(runId);
    setPlan(approvedRun.mitigation_plan ?? plan);
    setState('approved');
  }

  if (!scenario) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-slate-950 p-6 text-slate-100">
        <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6 text-center shadow-2xl">
          <p className="text-lg font-semibold">{error ? 'Unable to load Nexus-SCM scenario' : 'Loading Nexus-SCM console...'}</p>
          {error ? <p className="mt-2 text-sm text-red-300">Backend request failed: {error}</p> : null}
        </div>
      </main>
    );
  }

  const shipment = scenario.shipments[0];
  const disrupted = state !== 'idle';

  return (
    <main className="min-h-screen bg-slate-950 p-4 text-slate-100 md:p-6">
      <div className="mx-auto max-w-7xl space-y-4">
        <header className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-800 bg-slate-900/90 p-4">
          <div>
            <h1 className="text-2xl font-bold text-white">Nexus-SCM Operations Console</h1>
            <p className="text-sm text-slate-400">Deterministic crisis simulator - {scenario.name}</p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <StatusPill state={state} />
            <button onClick={simulate} disabled={state === 'processing'} className="rounded-lg bg-amber-400 px-4 py-2 font-semibold text-slate-950 disabled:cursor-not-allowed disabled:opacity-60">Simulate Suez Collapse</button>
          </div>
        </header>

        {error ? <div className="rounded-xl border border-red-500/40 bg-red-950/60 p-3 text-red-100">{error}</div> : null}

        <section className="grid gap-4 lg:grid-cols-[1.4fr_0.9fr]">
          <div className="space-y-4">
            <div className="grid gap-3 md:grid-cols-4">
              <Metric label="Shipment" value={shipment.shipment_id} detail={shipment.vessel} />
              <Metric label="Cargo" value={shipment.hs_code} detail={shipment.cargo} />
              <Metric label="Idle exposure" value="$5.4M" detail="$2.7M per day" />
              <Metric label="Token savings" value={`${tokenStats.avoided}`} detail={`remote cost $${tokenStats.cost.toFixed(3)}`} />
            </div>
            <OperationsMap scenario={scenario} plan={plan} disrupted={disrupted} />
            <Blueprint plan={plan} runId={runId} approved={state === 'approved'} onApprove={approve} />
          </div>
          <div className="space-y-4">
            <section className="rounded-2xl border border-slate-700 bg-slate-900/80 p-4">
              <div className="flex items-start gap-3">
                <AlertTriangle className="mt-1 h-5 w-5 text-red-300" />
                <div>
                  <h2 className="font-semibold text-white">{scenario.incident.label}</h2>
                  <p className="mt-1 text-sm text-slate-400">{scenario.incident.summary}</p>
                  <p className="mt-2 text-xs uppercase tracking-wide text-red-300">{scenario.incident.severity} - radius {scenario.incident.geofence.radius_km} km</p>
                </div>
              </div>
            </section>
            <AgentConsole events={events} />
          </div>
        </section>
      </div>
    </main>
  );
}

function StatusPill({ state }: { state: UiState }) {
  const color = state === 'approved' || state === 'resolved' ? 'bg-emerald-500/20 text-emerald-200' : state === 'processing' ? 'bg-amber-500/20 text-amber-200' : state === 'disrupted' ? 'bg-red-500/20 text-red-200' : 'bg-slate-700 text-slate-200';
  const Icon = state === 'approved' || state === 'resolved' ? CheckCircle2 : RadioTower;
  return <span className={`inline-flex items-center gap-2 rounded-full px-3 py-2 text-sm font-semibold ${color}`}><Icon className="h-4 w-4" />{state}</span>;
}

function Metric({ label, value, detail }: { label: string; value: string; detail: string }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/80 p-3">
      <p className="text-xs uppercase tracking-wide text-slate-500">{label}</p>
      <p className="mt-1 text-lg font-bold text-white">{value}</p>
      <p className="truncate text-xs text-slate-400">{detail}</p>
    </div>
  );
}
