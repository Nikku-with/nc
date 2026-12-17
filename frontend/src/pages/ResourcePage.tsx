import { Activity, ArrowDownToLine, ArrowUpFromLine, Cpu, HardDrive, MemoryStick, Server, Timer, TriangleAlert, type LucideIcon } from 'lucide-react';
import { StatusPill } from '../components/StatusPill';
import { ResourceChart } from './OverviewPage';
import { formatBytes, formatPercent, formatUptime } from '../lib/format';
import type { DashboardData, HealthStatus } from '../types';

function DetailMetric({ icon: Icon, label, value, note, progress }: { icon: LucideIcon; label: string; value: string; note: string; progress?: number | null }) {
  const pct = progress == null ? null : Math.max(0, Math.min(100, progress));
  return <div className="detail-metric"><div className="detail-metric-heading"><span className="detail-metric-icon"><Icon size={16} /></span><span>{label}</span></div><strong>{value}</strong><p>{note}</p><div className={`detail-progress${pct == null ? ' is-empty' : ''}`}>{pct != null && <span style={{ width: `${pct}%` }} />}</div></div>;
}

export function ResourcePage({ data, health }: { data: DashboardData | null; health: HealthStatus | null }) {
  const metrics = data?.host_metrics;
  const net = metrics?.network;
  return (
    <div className="page-stack">
      <section className="page-heading-row"><div><div className="eyebrow page-eyebrow"><span className="eyebrow-mark" /> OPERATIONS <span className="eyebrow-slash">/</span> TELEMETRY</div><h1>Resource monitor<span className="heading-period">.</span></h1><p className="page-subtitle">Live measurements from the panel host. Server-container telemetry is not connected.</p></div><StatusPill state={metrics?.scope === 'restricted' ? 'warning' : health?.status === 'ok' ? 'online' : 'warning'} label={metrics?.scope === 'restricted' ? 'Admin only' : health?.status === 'ok' ? 'Live samples' : 'Check service health'} /></section>
      <div className={`inline-alert ${metrics?.scope === 'restricted' ? 'inline-alert--warning' : 'inline-alert--info'}`}><TriangleAlert size={17} /><div><strong>{metrics?.scope === 'restricted' ? 'Host telemetry is restricted' : 'Scope matters'}</strong><span>{metrics?.scope === 'restricted' ? 'Only owner and admin roles can view panel-host resource counters. Per-server telemetry will require an isolated runtime integration.' : 'These CPU, memory and disk readings describe the machine running BHAVY X NIK, not any individual bot or server.'}</span></div></div>
      <section className="detail-metrics-grid">
        <DetailMetric icon={Cpu} label="Panel host CPU" value={formatPercent(metrics?.cpu_percent)} note="Current utilization across the panel host." progress={metrics?.cpu_percent} />
        <DetailMetric icon={MemoryStick} label="Panel host memory" value={formatPercent(metrics?.memory.percent)} note={metrics?.memory.used_bytes != null && metrics.memory.total_bytes != null ? `${formatBytes(metrics.memory.used_bytes)} used of ${formatBytes(metrics.memory.total_bytes)}.` : 'Memory data unavailable.'} progress={metrics?.memory.percent} />
        <DetailMetric icon={HardDrive} label="Data volume" value={formatPercent(metrics?.disk.percent)} note={metrics?.disk.used_bytes != null && metrics.disk.total_bytes != null ? `${formatBytes(metrics.disk.used_bytes)} used of ${formatBytes(metrics.disk.total_bytes)}.` : 'Disk data unavailable.'} progress={metrics?.disk.percent} />
      </section>
      <section className="panel-card telemetry-card resource-page-chart">
        <div className="panel-heading"><div><div className="panel-kicker"><Activity size={13} /> RECENT SAMPLES</div><h2>Host utilization</h2><p>Samples are recorded when dashboard telemetry is requested.</p></div><span className="chart-window-tag">IN-MEMORY · LAST 60 SAMPLES</span></div>
        <ResourceChart samples={data?.metrics_history ?? []} emptyMessage={metrics?.scope === 'restricted' ? 'Host telemetry is restricted to admins' : undefined} />
      </section>
      <section className="content-grid content-grid--bottom">
        <div className="panel-card network-card"><div className="panel-kicker"><ArrowDownToLine size={13} /> NETWORK COUNTERS</div><h2>Host interface totals</h2><p className="network-caption">Cumulative OS network I/O counters; not per-server bandwidth.</p><div className="network-counters"><div><span className="network-counter-icon network-counter-icon--down"><ArrowDownToLine size={15} /></span><span><small>Received</small><strong>{formatBytes(net?.bytes_received)}</strong></span></div><div><span className="network-counter-icon network-counter-icon--up"><ArrowUpFromLine size={15} /></span><span><small>Sent</small><strong>{formatBytes(net?.bytes_sent)}</strong></span></div></div></div>
        <div className="panel-card runtime-card"><div className="panel-kicker"><Server size={13} /> PANEL PROCESS</div><div className="runtime-card-body"><div className="runtime-engine-icon"><Timer size={19} /></div><div><h2>{formatUptime(metrics?.uptime_seconds)} host uptime</h2><p>API process resident memory: {formatBytes(metrics?.process_memory_bytes)}.</p></div></div><div className="runtime-card-foot"><StatusPill state={data?.hosting_runtime.available ? 'online' : 'warning'} label={data?.hosting_runtime.available ? 'Runtime ready' : 'No isolated runtime'} /><span>MEASURED {metrics?.sampled_at ? new Date(metrics.sampled_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : '—'}</span></div></div>
      </section>
      <div className="scope-note"><span className="scope-note-icon"><Activity size={14} /></span><span>History is held in memory by this API process. It resets on restart; no long-term metric store is configured.</span></div>
    </div>
  );
}
