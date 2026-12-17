import { useEffect, useState } from 'react';
import { ArrowDownWideNarrow, ArrowRight, Boxes, Cpu, HardDrive, RefreshCw, Server, TriangleAlert } from 'lucide-react';
import { StatusPill } from '../components/StatusPill';
import { api } from '../lib/api';
import { formatDate } from '../lib/format';
import type { ServerRecord } from '../types';

interface ServerResponse {
  items: ServerRecord[];
  provisioning_available: boolean;
  message: string;
}

export function ServersPage({ refreshKey }: { refreshKey: number }) {
  const [items, setItems] = useState<ServerRecord[]>([]);
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const result = await api<ServerResponse>('/servers');
      setItems(result.items);
      setMessage(result.message);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Unable to load server inventory.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { void load(); }, [refreshKey]);

  function stateFor(status: string): 'online' | 'warning' | 'offline' | 'neutral' {
    if (status === 'online') return 'online';
    if (status === 'error' || status === 'suspended') return 'warning';
    if (status === 'offline') return 'offline';
    return 'neutral';
  }

  return (
    <div className="page-stack">
      <section className="page-heading-row">
        <div><div className="eyebrow page-eyebrow"><span className="eyebrow-mark" /> HOSTING <span className="eyebrow-slash">/</span> INVENTORY</div><h1>My servers<span className="heading-period">.</span></h1><p className="page-subtitle">A private inventory of instances assigned to your account.</p></div>
        <button className="button button-outline" onClick={() => void load()} disabled={loading}><RefreshCw size={15} className={loading ? 'spin-icon' : ''} /> Refresh inventory</button>
      </section>

      <div className="provisioning-notice" role="status"><div className="provisioning-icon"><TriangleAlert size={17} /></div><div><strong>Provisioning is intentionally disabled</strong><span>{message || 'Connect and validate an isolated container runtime before running user workloads.'}</span></div><span className="notice-tag">RUNTIME NOT CONFIGURED</span></div>

      <section className="server-list-card panel-card">
        <div className="server-list-heading"><div><div className="panel-kicker"><Boxes size={13} /> WORKSPACE INVENTORY</div><h2>Instances <span>{items.length}</span></h2></div><div className="server-list-tools"><span><ArrowDownWideNarrow size={14} /> Recently added</span><button className="icon-button" onClick={() => void load()} aria-label="Refresh server inventory"><RefreshCw size={15} /></button></div></div>
        {error && <div className="inline-alert inline-alert--error"><TriangleAlert size={17} /><div><strong>Could not load inventory</strong><span>{error}</span></div><button onClick={() => void load()}>Retry</button></div>}
        {loading ? <div className="table-loading"><span className="button-spinner" /> Loading server inventory…</div> : items.length === 0 ? <div className="server-empty-state"><div className="empty-hex"><Server size={24} /></div><h3>No servers in this workspace</h3><p>There are no server records assigned to your account. This panel does not create placeholder instances.</p><div className="empty-state-foot"><span className="empty-state-dot" /> The container adapter must be configured before a server can be provisioned.</div></div> : <div className="table-scroll"><table className="data-table"><thead><tr><th>Server</th><th>Runtime</th><th>Status</th><th>Resource limits</th><th>Created</th><th aria-label="Actions" /></tr></thead><tbody>{items.map((server) => <tr key={server.id}><td><div className="server-name-cell"><span className="server-table-icon"><Server size={16} /></span><span><strong>{server.name}</strong><small>{server.id.slice(0, 8)}</small></span></div></td><td><span className="runtime-type">{server.runtime}</span></td><td><StatusPill state={stateFor(server.status)} label={server.status} /></td><td><div className="limits-cell"><span><Cpu size={12} />{server.limits.cpu_millicores == null ? '—' : `${server.limits.cpu_millicores}m`}</span><span><HardDrive size={12} />{server.limits.memory_mb == null ? '—' : `${server.limits.memory_mb} MB`}</span></div></td><td>{formatDate(server.created_at)}</td><td><button className="icon-button row-action" aria-label={`Open ${server.name}`} disabled title="Lifecycle actions are unavailable until a runtime adapter is configured"><ArrowRight size={16} /></button></td></tr>)}</tbody></table></div>}
      </section>
      <div className="scope-note"><span className="scope-note-icon"><Server size={14} /></span><span>Only real database records are shown. Server lifecycle operations are not wired to a runtime yet.</span></div>
    </div>
  );
}
