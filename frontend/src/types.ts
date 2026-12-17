export type UserRole = 'owner' | 'admin' | 'user';

export interface User {
  id: string;
  username: string;
  role: UserRole;
  is_active: boolean;
  must_change_password: boolean;
  created_at: string;
}

export interface AuthStatus {
  setup_required: boolean;
  setup_open: boolean;
  setup_token_required: boolean;
  login_available: boolean;
  csrf_cookie_name: string;
}

export interface HealthStatus {
  status: 'ok' | 'degraded' | string;
  database: 'connected' | 'unavailable' | string;
  hosting_runtime: {
    available: boolean;
    adapter: string;
    message: string;
  };
  checked_at: string;
}

export interface ResourceBlock {
  percent: number | null;
  used_bytes: number | null;
  total_bytes: number | null;
}

export interface HostMetrics {
  sampled_at: string;
  scope: 'panel-host' | string;
  cpu_percent: number | null;
  memory: ResourceBlock;
  disk: ResourceBlock;
  network: {
    bytes_received: number | null;
    bytes_sent: number | null;
  };
  process_memory_bytes: number | null;
  uptime_seconds: number | null;
}

export interface ServerCounts {
  total: number;
  online: number;
  offline: number;
  suspended: number;
  error: number;
}

export interface ActivityEvent {
  id: number;
  action: string;
  summary: string;
  target_type: string | null;
  target_id: string | null;
  severity: string;
  created_at: string;
}

export interface DashboardData {
  generated_at: string;
  server_counts: ServerCounts;
  host_metrics: HostMetrics;
  metrics_history: HostMetrics[];
  hosting_runtime: {
    available: boolean;
    adapter: string;
    message: string;
  };
  recent_activity: ActivityEvent[];
}

export interface ServerRecord {
  id: string;
  name: string;
  runtime: string;
  status: 'provisioning' | 'online' | 'offline' | 'suspended' | 'error' | string;
  limits: {
    cpu_millicores: number | null;
    memory_mb: number | null;
    disk_mb: number | null;
  };
  created_at: string;
}
