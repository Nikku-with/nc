import { useEffect, useState } from 'react';
import { Activity, ArrowDownWideNarrow, CircleAlert, CircleCheck, Clock3, RefreshCw, ShieldCheck, TriangleAlert } from 'lucide-react';
import { api } from '../lib/api';
import { formatDate, formatRelativeTime } from '../lib/format';
import type { ActivityEvent } from '../types';

export function ActivityPage({ refreshKey }: { refreshKey: number }) {
  const [items, setItems] = useState<ActivityEvent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const result = await api<{ items: ActivityEvent[] }>('/activity?limit=100');
      setItems(result.items);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Unable to load audit history.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { void load(); }, [refreshKey]);

  return (
    <div className="page-stack">
      <section className="page-heading-row"><div><div className="eyebrow page-eyebrow"><span className="eyebrow-mark" /> OPERATIONS <span className="eyebrow-slash">/</span> AUDIT</div><h1>Activity logs<span className="heading-period">.</span></h1><p className="page-subtitle">A chronological record of sign-ins and administrative changes.</p></div><button className="button button-outline" onClick={() => void load()} disabled={loading}><RefreshCw size={15} className={loading ? 'spin-icon' : ''} /> Refresh log</button></section>
      <div className="audit-summary-strip"><div><span className="audit-summary-icon"><ShieldCheck size={16} /></span><span><strong>{items.length}</strong><small>events available</small></span></div><div className="audit-summary-note"><CircleCheck size={15} /> Events are recorded by the API; this view never invents activity.</div></div>
      <section className="panel-card audit-card">
        <div className="audit-toolbar"><div><div className="panel-kicker"><Activity size={13} /> AUDIT TRAIL</div><h2>All events <span>{items.length}</span></h2></div><div className="audit-filter-label"><ArrowDownWideNarrow size={14} /> Newest first</div></div>
        {error && <div className="inline-alert inline-alert--error" role="alert"><TriangleAlert size={17} /><div><strong>Audit log unavailable</strong><span>{error}</span></div><button onClick={() => void load()}>Retry</button></div>}
        {loading ? <div className="table-loading"><span className="button-spinner" /> Loading audit trail…</div> : items.length === 0 ? <div className="audit-empty"><div className="empty-hex"><Activity size={24} /></div><h3>No events to show</h3><p>Once you sign in or make a panel change, the event will appear here.</p></div> : <div className="audit-list">{items.map((event) => {
          const warning = event.severity === 'warning' || event.severity === 'error';
          const Icon = warning ? CircleAlert : CircleCheck;
          return <article className="audit-event" key={event.id}><div className={`audit-event-icon${warning ? ' is-warning' : ''}`}><Icon size={16} /></div><div className="audit-event-body"><div className="audit-event-title"><strong>{event.summary}</strong>{warning && <span className="severity-chip">{event.severity}</span>}</div><div className="audit-event-meta"><span className="audit-action">{event.action.replaceAll('.', ' / ')}</span>{event.target_type && <><span className="audit-meta-dot">·</span><span>{event.target_type}{event.target_id ? ` · ${event.target_id.slice(0, 8)}` : ''}</span></>}</div></div><div className="audit-event-time"><time dateTime={event.created_at} title={formatDate(event.created_at)}><Clock3 size={13} />{formatRelativeTime(event.created_at)}</time><span>{new Date(event.created_at).toLocaleString()}</span></div></article>;
        })}</div>}
      </section>
      <div className="scope-note"><span className="scope-note-icon"><ShieldCheck size={14} /></span><span>Audit records avoid storing passwords, setup tokens, session IDs or other secrets.</span></div>
    </div>
  );
}
