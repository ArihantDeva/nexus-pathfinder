import type { MitigationPlan } from '@/lib/types';
import { manifestUrl } from '@/lib/api';

function money(value: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(value);
}

export function Blueprint({ plan, runId, approved, onApprove }: { plan: MitigationPlan | null; runId: string | null; approved: boolean; onApprove: () => void }) {
  if (!plan) {
    return (
      <section className="rounded-2xl border border-slate-700 bg-slate-900/80 p-4">
        <h2 className="text-lg font-semibold text-white">Mitigation blueprint</h2>
        <p className="mt-3 text-sm text-slate-400">Blueprint appears after the collaboration loop approves a route.</p>
      </section>
    );
  }
  return (
    <section className="rounded-2xl border border-slate-700 bg-slate-900/80 p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-white">Mitigation blueprint</h2>
          <p className="text-sm text-emerald-300">plan approved - iteration {plan.iteration} - compliance {plan.compliance.status}</p>
        </div>
        <div className="flex gap-2">
          {runId ? <a className="rounded-lg bg-sky-500 px-3 py-2 text-sm font-semibold text-slate-950" href={manifestUrl(runId)}>Download Manifest</a> : null}
          <button className="rounded-lg bg-emerald-500 px-3 py-2 text-sm font-semibold text-slate-950 disabled:opacity-50" onClick={onApprove} disabled={!runId || approved}>{approved ? 'Execution approved' : 'Approve & Execute'}</button>
        </div>
      </div>
      <div className="mt-4 grid gap-3 md:grid-cols-4">
        <Metric label="Supplier" value={plan.selected_supplier.supplier_id} detail={`${plan.selected_supplier.location}, ${plan.selected_supplier.country}`} />
        <Metric label="ETA impact" value={`+${plan.eta_impact_hours}h`} detail="vs original delivery" />
        <Metric label="Added cost" value={money(plan.cost_impact_usd)} detail="reroute and sourcing" />
        <Metric label="Avoided loss" value={money(plan.avoided_loss_usd)} detail="downtime exposure" />
      </div>
      <div className="mt-4 rounded-xl bg-slate-950/80 p-3 text-sm text-slate-200">
        <p className="font-semibold text-white">Selected route</p>
        <p>{plan.selected_route.label}</p>
        <p className="mt-2 text-slate-400">{plan.recommendation}</p>
      </div>
      <div className="mt-4 grid gap-3 md:grid-cols-3">
        {plan.candidate_suppliers.map((supplier) => (
          <div key={supplier.supplier_id} className="rounded-xl border border-slate-800 bg-slate-950/70 p-3">
            <div className="flex items-center justify-between gap-2">
              <p className="font-semibold text-white">{supplier.supplier_id}</p>
              <span className={supplier.status === 'approved' ? 'text-emerald-300' : supplier.status === 'rejected' ? 'text-red-300' : 'text-amber-300'}>{supplier.status}</span>
            </div>
            <p className="text-sm text-slate-300">{supplier.location} - {supplier.risk} risk</p>
            <p className="mt-2 text-xs text-slate-400">{supplier.reason}</p>
          </div>
        ))}
      </div>
    </section>
  );
}

function Metric({ label, value, detail }: { label: string; value: string; detail: string }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-3">
      <p className="text-xs uppercase tracking-wide text-slate-500">{label}</p>
      <p className="mt-1 text-xl font-bold text-white">{value}</p>
      <p className="text-xs text-slate-400">{detail}</p>
    </div>
  );
}
