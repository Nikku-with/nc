import { useMemo } from 'react';
import { motion } from 'framer-motion';
import { Activity, ArrowDownToLine, ArrowUpRight, Boxes, Cpu, HardDrive, MemoryStick, RefreshCw, Server, ShieldCheck, Timer, TriangleAlert, type LucideIcon } from 'lucide-react';
import { StatusPill } from '../components/StatusPill';
import { formatBytes, formatPercent, formatRelativeTime, formatUptime } from '../lib/format';
import type { ActivityEvent, DashboardData, HealthStatus, HostMetrics } from '../types';

function MetricCard({ title, value, unit, detail, icon: Icon, accent, percent }: {
  title: string;
  value: string;
  unit?: string;
  detail: string;
  icon: LucideIcon;
  accent: 'cyan' | 'mint' | 'blue' | 'amber';
  percent?: number | null;
}) {
  const safePercent = percent == null ? null : Math.min(100, Math.max(0, percent));
  return (
    <motion.article className={`metric-card metric-card--${accent}`} initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.35 }}>
      <div className="metric-card-top"><span className="metric-icon"><Icon size={17} strokeWidth={1.8} /></span><span className="metric-scope">{title === 'Hosting instances' ? 'INVENTORY' : 'PANEL HOST'}</span></div>
      <div className="metric-card-value">{value}{unit && <span>{unit}</span>}</div>
      <div className="metric-card-detail">{detail}</div>
      <div className={`metric-track${safePercent === null ? ' metric-track--empty' : ''}`} aria-label={safePercent === null ? 'Metric unavailable' : `${title} ${safePercent}%`}>
        {safePercent !== null && <span style={{ width: `${safePercent}%` }} />}
      </div>
    </motion.article>
  );
}

export function ResourceChart({ samples, emptyMessage = 'Collecting real host telemetry' }: { samples: HostMetrics[]; emptyMessage?: string }) {
  const paths = useMemo(() => {
    const makePath = (values: Array<number | null | undefined>) => {
      const points = values.map((value, index) => ({ value, index })).filter((point): point is { value: number; index: number } => typeof point.value === 'number' && Number.isFinite(point.value));
      if (points.length < 2 || samples.length < 2) return '';
      return points.map(({ value, index }, pointIndex) => {
        const x = (index / (samples.length - 1)) * 100;
        const y = 88 - Math.min(100, Math.max(0, value)) * 0.78;
        return `${pointIndex === 0 ? 'M' : 'L'} ${x.toFixed(2)} ${y.toFixed(2)}`;
      }).join(' ');
    };
    return {
      cpu: makePath(samples.map((item) => item.cpu_percent)),
      memory: makePath(samples.map((item) => item.memory.percent)),
    };
  }, [samples]);

  const current = samples[samples.length - 1];
  const hasLine = Boolean(paths.cpu || paths.memory);
  return (
    <div className="resource-chart-wrap">
      <div className="chart-summary">
        <div><span className="chart-legend-dot chart-legend-dot--cpu" /> <span>CPU</span> <strong>{formatPercent(current?.cpu_percent)}</strong></div>
        <div><span className="chart-legend-dot chart-legend-dot--memory" /> <span>Memory</span> <strong>{formatPercent(current?.memory.percent)}</strong></div>
      </div>
      <div className={`resource-chart${hasLine ? '' : ' resource-chart--empty'}`}>
        <div className="chart-y-axis" aria-hidden="true"><span>100%</span><span>50%</span><span>0%</span></div>
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" role="img" aria-label={hasLine ? 'Measured panel host CPU and memory over recent samples' : 'Waiting for measured resource samples'}>
          <defs>
            <linearGradient id="cpu-area" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#77e8f4" stopOpacity=".2" /><stop offset="1" stopColor="#77e8f4" stopOpacity="0" /></linearGradient>
            <linearGradient id="memory-area" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#8ee7c7" stopOpacity=".16" /><stop offset="1" stopColor="#8ee7c7" stopOpacity="0" /></linearGradient>
          </defs>
          {[10, 49, 88].map((y) => <line key={y} x1="0" x2="100" y1={y} y2={y} className="chart-grid-line" />)}
          {paths.cpu && <><path d={`${paths.cpu} L 100 100 L 0 100 Z`} fill="url(#cpu-area)" /><path d={paths.cpu} className="chart-line chart-line--cpu" /></>}
          {paths.memory && <><path d={`${paths.memory} L 100 100 L 0 100 Z`} fill="url(#memory-area)" /><path d={paths.memory} className="chart-line chart-line--memory" /></>}
          {current && !hasLine && <circle cx="100" cy="88" r="1.8" className="chart-current-point" />}
        </svg>
        {!hasLine && <div className="chart-empty-label"><span className="chart-pulse" />{emptyMessage}</div>}
      </div>
      <div className="chart-x-axis"><span>{samples.length ? 'Earlier samples' : 'No samples yet'}</span><span>{current ? new Intl.DateTimeFormat(undefined, { hour: '2-digit', minute: '2-digit' }).format(new Date(current.sampled_at)) : 'Awaiting data'}</span></div>
    </div>
  );
}

function ActivityRow({ event }: { event: ActivityEvent }) {
  const isWarning = event.severity === 'warning' || event.severity === 'error';
  return (
    <div className="activity-row">
      <span className={`activity-icon${isWarning ? ' activity-icon--warning' : ''}`}>{isWarning ? <TriangleAlert size={15} /> : <ShieldCheck size={15} />}</span>
      <div className="activity-copy"><strong>{event.summary}</strong><span>{event.action.replaceAll('.', ' · ')}</span></div>
      <time>{formatRelativeTime(event.created_at)}</time>
    </div>
  );
}

export function OverviewPage({ username, data, health, loading, error, onRefresh, onNavigate }: {
  username: string;
  data: DashboardData | null;
  health: HealthStatus | null;
  loading: boolean;
  error: string | null;
  onRefresh: () => void;
  onNavigate: (page: 'servers' | 'resources' | 'activity' | 'settings' | 'admin') => void;
}) {
  const counts = data?.server_counts;
  const metrics = data?.host_metrics;
  const memory = metrics?.memory;
  const disk = metrics?.disk;
  const checkedTime = metrics?.sampled_at ? new Intl.DateTimeFormat(undefined, { hour: '2-digit', minute: '2-digit' }).format(new Date(metrics.sampled_at)) : '—';

  return (
    <div className="page-stack">
      <section className="page-heading-row">
        <div>
          <div className="eyebrow page-eyebrow"><span className="eyebrow-mark" /> CONTROL CENTER <span className="eyebrow-slash">/</span> OVERVIEW</div>
          <h1>Good to see you, <span className="heading-name">{username}.</span></h1>
          <p className="page-subtitle">A clear view of your panel, resources and hosting inventory.</p>
        </div>
        <div className="heading-actions">
          <span className="last-updated"><span className="live-ring" />{data ? `Updated ${checkedTime}` : 'Waiting for telemetry'}</span>
          <button className="button button-outline" onClick={onRefresh} disabled={loading} aria-label="Refresh dashboard"><RefreshCw size={15} className={loading ? 'spin-icon' : ''} /> Refresh</button>
        </div>
      </section>

      {error && <div className="inline-alert inline-alert--error" role="alert"><TriangleAlert size={17} /><div><strong>Dashboard data could not be loaded</strong><span>{error}</span></div><button onClick={onRefresh}>Try again</button></div>}

      <section className="health-banner">
        <div className="health-banner-icon"><ShieldCheck size={20} /></div>
        <div className="health-banner-copy">
          <div><strong>{health?.status === 'ok' ? 'Control plane operational' : health?.status === 'degraded' ? 'Control plane needs attention' : 'Checking control plane'}</strong><span className="health-banner-dot">·</span><span className="health-banner-status">{health?.database === 'connected' ? 'Database connected' : 'Database status unavailable'}</span></div>
          <p>{data?.hosting_runtime.message ?? health?.hosting_runtime.message ?? 'Live health checks are being loaded.'}</p>
        </div>
        <div className="health-banner-badge"><span className={`health-orb${health?.status === 'ok' ? ' is-online' : ''}`} />{health?.status === 'ok' ? 'CONTROL PLANE HEALTHY' : 'HEALTH CHECK'}</div>
      </section>

      <section className="metrics-grid" aria-label="Current panel metrics">
        <MetricCard title="Hosting instances" value={counts ? String(counts.total) : '—'} detail={counts ? `${counts.online} online · ${counts.offline} offline` : 'Inventory data unavailable'} icon={Server} accent="cyan" percent={counts && counts.total > 0 ? (counts.online / counts.total) * 100 : null} />
        <MetricCard title="Panel CPU" value={metrics?.cpu_percent == null ? '—' : metrics.cpu_percent.toFixed(1)} unit={metrics?.cpu_percent == null ? undefined : '%'} detail="Control-plane host · current sample" icon={Cpu} accent="blue" percent={metrics?.cpu_percent} />
        <MetricCard title="Panel memory" value={formatPercent(memory?.percent)} detail={memory?.used_bytes != null && memory.total_bytes != null ? `${formatBytes(memory.used_bytes)} of ${formatBytes(memory.total_bytes)} used` : 'Host memory unavailable'} icon={MemoryStick} accent="mint" percent={memory?.percent} />
        <MetricCard title="Panel storage" value={formatPercent(disk?.percent)} detail={disk?.used_bytes != null && disk.total_bytes != null ? `${formatBytes(disk.used_bytes)} of ${formatBytes(disk.total_bytes)} used` : 'Data-volume storage unavailable'} icon={HardDrive} accent="amber" percent={disk?.percent} />
      </section>

      <section className="content-grid content-grid--overview">
        <div className="panel-card telemetry-card">
          <div className="panel-heading">
            <div><div className="panel-kicker"><Activity size={13} /> LIVE TELEMETRY</div><h2>Resource activity</h2><p>Measured panel-host utilization, not per-server estimates.</p></div>
            <button className="panel-action" onClick={() => onNavigate('resources')} aria-label="Open resource monitor"><ArrowUpRight size={17} /></button>
          </div>
          <ResourceChart samples={data?.metrics_history ?? []} emptyMessage={data?.host_metrics.scope === 'restricted' ? 'Host telemetry is restricted to admins' : undefined} />
          <div className="telemetry-footer"><span><Timer size={14} /> Host uptime <strong>{formatUptime(metrics?.uptime_seconds)}</strong></span><span><HardDrive size={14} /> API process <strong>{formatBytes(metrics?.process_memory_bytes)}</strong></span></div>
        </div>

        <div className="panel-card activity-card">
          <div className="panel-heading">
            <div><div className="panel-kicker"><ShieldCheck size={13} /> AUDIT TRAIL</div><h2>Recent activity</h2><p>Security-relevant actions from your panel.</p></div>
            <button className="panel-action" onClick={() => onNavigate('activity')} aria-label="View all activity"><ArrowUpRight size={17} /></button>
          </div>
          <div className="activity-list">
            {data?.recent_activity.length ? data.recent_activity.slice(0, 5).map((event) => <ActivityRow key={event.id} event={event} />) : <div className="empty-inline"><div className="empty-inline-icon"><Activity size={17} /></div><strong>No activity recorded yet</strong><span>Sign-ins and account changes will appear here.</span></div>}
          </div>
          <button className="text-link activity-link" onClick={() => onNavigate('activity')}>Open activity log <ArrowUpRight size={14} /></button>
        </div>
      </section>

      <section className="content-grid content-grid--bottom">
        <div className="panel-card inventory-card">
          <div className="panel-heading panel-heading--compact">
            <div><div className="panel-kicker"><Server size={13} /> HOSTING INVENTORY</div><h2>Your servers</h2></div>
            <button className="text-link" onClick={() => onNavigate('servers')}>View inventory <ArrowUpRight size={14} /></button>
          </div>
          {counts?.total ? <div className="inventory-summary">
            <div className="inventory-count"><strong>{counts.total}</strong><span>registered instances</span></div>
            <div className="inventory-statuses"><StatusPill state="online" label={`${counts.online} online`} /><StatusPill state={counts.error > 0 ? 'warning' : 'neutral'} label={`${counts.error} errors`} /><StatusPill state="offline" label={`${counts.suspended} suspended`} /></div>
          </div> : <div className="inventory-empty"><div className="inventory-empty-graphic"><Server size={23} /><span className="inventory-empty-spark" /></div><div><strong>{counts ? 'No hosting instances yet' : 'Inventory unavailable'}</strong><p>{counts ? 'Your workspace is ready. Provisioning stays locked until an isolated runtime is configured.' : 'Could not retrieve server inventory.'}</p></div><button className="button button-small button-outline" onClick={() => onNavigate('servers')}>View servers <ArrowUpRight size={14} /></button></div>}
        </div>
        <div className="panel-card runtime-card">
          <div className="panel-kicker"><HardDrive size={13} /> RUNTIME ENGINE</div>
          <div className="runtime-card-body"><div className="runtime-engine-icon"><Boxes size={19} /></div><div><h2>{data?.hosting_runtime.available ? 'Runtime connected' : 'Not connected'}</h2><p>{data?.hosting_runtime.message ?? 'Runtime availability has not been confirmed.'}</p></div></div>
          <div className="runtime-card-foot"><StatusPill state={data?.hosting_runtime.available ? 'online' : 'warning'} label={data?.hosting_runtime.available ? 'Available' : 'Provisioning disabled'} /><span>ISOLATION REQUIRED</span></div>
        </div>
      </section>
      <div className="scope-note"><span className="scope-note-icon"><ArrowDownToLine size={14} /></span><span>Host metrics reflect the control-plane machine only. They are not server-container usage.</span><span className="scope-note-time">{metrics?.sampled_at ? new Date(metrics.sampled_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : ''}</span></div>
    </div>
  );
}
