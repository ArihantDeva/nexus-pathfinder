import type { Incident, MitigationPlan, Scenario } from '@/lib/types';

function project(lat: number, lng: number) {
  const x = ((lng + 180) / 360) * 1000;
  const y = ((90 - lat) / 180) * 520;
  return `${x.toFixed(1)},${y.toFixed(1)}`;
}

function polyline(points: { lat: number; lng: number }[]) {
  return points.map((point) => project(point.lat, point.lng)).join(' ');
}

function circlePosition(incident: Incident) {
  const [x, y] = project(incident.geofence.center.lat, incident.geofence.center.lng).split(',').map(Number);
  return { x, y };
}

export function OperationsMap({ scenario, plan, disrupted }: { scenario: Scenario; plan: MitigationPlan | null; disrupted: boolean }) {
  const shipment = scenario.shipments[0];
  const original = shipment.original_route.legs[0].coordinates;
  const approved = (plan?.selected_route ?? shipment.approved_route)?.legs[0].coordinates ?? [];
  const hazard = circlePosition(scenario.incident);
  const vessel = project(shipment.current_position.lat, shipment.current_position.lng).split(',').map(Number);

  return (
    <section className="rounded-2xl border border-slate-700 bg-slate-900/80 p-4 shadow-2xl">
      <div className="mb-3 flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-white">Live route map</h2>
          <p className="text-sm text-slate-400">Original corridor, Suez hazard, and approved Cape route</p>
        </div>
        <span className={`rounded-full px-3 py-1 text-xs font-bold ${disrupted ? 'bg-red-500/20 text-red-200' : 'bg-emerald-500/20 text-emerald-200'}`}>{disrupted ? 'SUEZ BLOCKED' : 'MONITORING'}</span>
      </div>
      <svg viewBox="0 0 1000 520" className="h-[360px] w-full rounded-xl bg-[#07111f] ring-1 ring-slate-800" role="img" aria-label="Operations route visualization">
        <defs>
          <linearGradient id="sea" x1="0" x2="1" y1="0" y2="1"><stop stopColor="#0f2743" /><stop offset="1" stopColor="#020617" /></linearGradient>
        </defs>
        <rect width="1000" height="520" fill="url(#sea)" />
        <g opacity="0.2" stroke="#94a3b8" strokeWidth="1">
          {[100,200,300,400,500,600,700,800,900].map((x) => <line key={`x${x}`} x1={x} x2={x} y1="0" y2="520" />)}
          {[100,200,300,400].map((y) => <line key={`y${y}`} x1="0" x2="1000" y1={y} y2={y} />)}
        </g>
        <polyline points={polyline(original)} fill="none" stroke={disrupted ? '#ef4444' : '#22c55e'} strokeWidth="5" strokeDasharray={disrupted ? '14 12' : '0'} strokeLinecap="round" />
        {approved.length > 0 && <polyline points={polyline(approved)} fill="none" stroke="#38bdf8" strokeWidth="5" strokeLinecap="round" />}
        <circle cx={hazard.x} cy={hazard.y} r="42" fill="#ef444433" stroke="#f87171" strokeWidth="3" />
        <text x={hazard.x + 48} y={hazard.y} fill="#fecaca" fontSize="18">Suez hazard</text>
        <circle cx={vessel[0]} cy={vessel[1]} r="9" fill="#facc15" stroke="#fef9c3" strokeWidth="3" />
        <text x={vessel[0] + 14} y={vessel[1] - 12} fill="#fde68a" fontSize="18">MV Meridian Link</text>
        {approved.map((point, index) => {
          const [x, y] = project(point.lat, point.lng).split(',').map(Number);
          return <circle key={`${point.lat}-${point.lng}-${index}`} cx={x} cy={y} r="5" fill="#7dd3fc" />;
        })}
      </svg>
    </section>
  );
}
