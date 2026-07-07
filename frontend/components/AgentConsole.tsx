import type { AgentEvent } from '@/lib/types';

export function AgentConsole({ events }: { events: AgentEvent[] }) {
  return (
    <section className="rounded-2xl border border-slate-700 bg-slate-950 p-4">
      <div className="mb-3 flex items-center justify-between">
        <h2 className="text-lg font-semibold text-white">Agent activity console</h2>
        <span className="text-xs text-slate-400">{events.length} events</span>
      </div>
      <div className="max-h-[360px] space-y-2 overflow-auto pr-1 font-mono text-xs">
        {events.length === 0 ? <p className="text-slate-500">Awaiting incident simulation.</p> : null}
        {events.map((event) => (
          <div key={event.id} className="rounded-lg border border-slate-800 bg-slate-900/80 p-2">
            <div className="flex items-center justify-between gap-3 text-slate-400">
              <span>#{event.sequence} {event.agent}</span>
              <span className={event.status === 'rejected' ? 'text-red-300' : event.status === 'approved' ? 'text-emerald-300' : 'text-sky-300'}>{event.event_type}</span>
            </div>
            <p className="mt-1 text-slate-100">{event.message}</p>
            {event.token_route ? (
              <p className="mt-1 text-slate-400">route {event.token_route.route_target} - score {event.token_route.score.toFixed(3)} - tokens {event.token_route.estimated_tokens}</p>
            ) : null}
          </div>
        ))}
      </div>
    </section>
  );
}
