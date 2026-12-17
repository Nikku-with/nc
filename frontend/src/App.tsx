import { useCallback, useEffect, useRef, useState } from 'react';
import { motion } from 'framer-motion';
import { AlertTriangle, ArrowRight, RefreshCw } from 'lucide-react';
import { AppShell, type PageKey, type Theme } from './components/AppShell';
import { BrandMark } from './components/BrandMark';
import type { ToastItem } from './components/Toast';
import { ActivityPage } from './pages/ActivityPage';
import { AdminPage } from './pages/AdminPage';
import { AuthPage } from './pages/AuthPage';
import { OverviewPage } from './pages/OverviewPage';
import { ResourcePage } from './pages/ResourcePage';
import { ServersPage } from './pages/ServersPage';
import { SettingsPage } from './pages/SettingsPage';
import { ApiError, api, jsonBody, setCsrfCookieName } from './lib/api';
import type { AuthStatus, DashboardData, HealthStatus, User } from './types';

type Gate = 'checking' | 'setup' | 'login' | 'ready' | 'error';

function readStoredTheme(): Theme {
  try {
    return localStorage.getItem('bxn-theme') === 'light' ? 'light' : 'dark';
  } catch {
    return 'dark';
  }
}

function ServiceScreen({ message, retry, health }: { message: string; retry: () => void; health: HealthStatus | null }) {
  return (
    <main className="service-screen">
      <div className="auth-grid-glow" aria-hidden="true" />
      <div className="service-card">
        <BrandMark />
        <div className="service-error-icon"><AlertTriangle size={22} /></div>
        <div className="eyebrow page-eyebrow">CONTROL PLANE · SERVICE CHECK</div>
        <h1>We could not complete<br /><span>the connection.</span></h1>
        <p>{message}</p>
        <div className="service-health-list"><span><i className={health ? 'health-dot is-online' : 'health-dot'} /> API {health ? 'reachable' : 'unreachable'}</span><span><i className={health?.database === 'connected' ? 'health-dot is-online' : 'health-dot'} /> Database {health?.database === 'connected' ? 'connected' : 'not confirmed'}</span></div>
        <button className="button button-primary" onClick={retry}><RefreshCw size={15} /> Retry connection</button>
        <small>Backend service required · API requests use this origin.</small>
      </div>
    </main>
  );
}

function LoadingScreen() {
  return <main className="loading-screen"><BrandMark /><span className="loading-orbit" /><p>Opening your control plane…</p></main>;
}

export default function App() {
  const [gate, setGate] = useState<Gate>('checking');
  const [authStatus, setAuthStatus] = useState<AuthStatus | null>(null);
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [bootError, setBootError] = useState('');
  const [authError, setAuthError] = useState<string | null>(null);
  const [authBusy, setAuthBusy] = useState(false);
  const [user, setUser] = useState<User | null>(null);
  const [page, setPage] = useState<PageKey>('overview');
  const [theme, setTheme] = useState<Theme>(readStoredTheme);
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [dashboardError, setDashboardError] = useState<string | null>(null);
  const [dashboardLoading, setDashboardLoading] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);
  const [toastItems, setToastItems] = useState<ToastItem[]>([]);
  const toastId = useRef(0);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try { localStorage.setItem('bxn-theme', theme); } catch { /* local preference is optional */ }
  }, [theme]);

  const bootstrap = useCallback(async () => {
    setGate('checking');
    setBootError('');
    setAuthError(null);
    try {
      const healthResult = await api<HealthStatus>('/health');
      setHealth(healthResult);
      const statusResult = await api<AuthStatus>('/auth/status');
      setCsrfCookieName(statusResult.csrf_cookie_name);
      setAuthStatus(statusResult);
      if (statusResult.setup_required) {
        setUser(null);
        setGate('setup');
        return;
      }
      try {
        const me = await api<{ user: User }>('/auth/me');
        setUser(me.user);
        setPage(me.user.must_change_password ? 'settings' : 'overview');
        setGate('ready');
      } catch (cause) {
        if (cause instanceof ApiError && cause.status === 401) {
          setUser(null);
          setGate('login');
        } else {
          throw cause;
        }
      }
    } catch (cause) {
      setBootError(cause instanceof Error ? cause.message : 'The API is unavailable.');
      setGate('error');
    }
  }, []);

  useEffect(() => { void bootstrap(); }, [bootstrap]);

  const showToast = useCallback((title: string, tone: ToastItem['tone'] = 'info', message?: string) => {
    const id = ++toastId.current;
    setToastItems((items) => [...items, { id, title, tone, message }].slice(-4));
    window.setTimeout(() => setToastItems((items) => items.filter((item) => item.id !== id)), 4800);
  }, []);

  const dismissToast = useCallback((id: number) => setToastItems((items) => items.filter((item) => item.id !== id)), []);

  const loadDashboard = useCallback(async (showLoading = false): Promise<boolean> => {
    if (showLoading) setDashboardLoading(true);
    try {
      const result = await api<DashboardData>('/dashboard');
      setDashboard(result);
      setDashboardError(null);
      if (showLoading) {
        const newHealth = await api<HealthStatus>('/health');
        setHealth(newHealth);
      }
      return true;
    } catch (cause) {
      if (cause instanceof ApiError && cause.status === 428) {
        setUser((current) => current ? { ...current, must_change_password: true } : current);
        setPage('settings');
      } else if (cause instanceof ApiError && cause.status === 401) {
        setUser(null);
        setGate('login');
      } else {
        setDashboardError(cause instanceof Error ? cause.message : 'Could not retrieve dashboard data.');
      }
      return false;
    } finally {
      if (showLoading) setDashboardLoading(false);
    }
  }, []);

  useEffect(() => {
    if (gate !== 'ready' || !user || user.must_change_password) return;
    void loadDashboard(true);
    const interval = window.setInterval(() => { void loadDashboard(false); }, 12_000);
    return () => window.clearInterval(interval);
  }, [gate, user?.id, user?.must_change_password, loadDashboard]);

  async function handleLogin(username: string, password: string) {
    setAuthBusy(true);
    setAuthError(null);
    try {
      const result = await api<{ user: User }>('/auth/login', { method: 'POST', body: jsonBody({ username, password }) });
      setUser(result.user);
      setPage(result.user.must_change_password ? 'settings' : 'overview');
      setGate('ready');
      showToast('Signed in', 'success', `Welcome back, ${result.user.username}.`);
    } catch (cause) {
      setAuthError(cause instanceof Error ? cause.message : 'Sign-in failed.');
    } finally {
      setAuthBusy(false);
    }
  }

  async function handleSetup(username: string, password: string, setupToken: string) {
    setAuthBusy(true);
    setAuthError(null);
    try {
      const result = await api<{ user: User }>('/auth/setup', { method: 'POST', body: jsonBody({ username, password, setup_token: setupToken || null }) });
      setUser(result.user);
      setPage('overview');
      setGate('ready');
      showToast('Owner account ready', 'success', 'Your account has full control of this panel.');
      setAuthStatus((current) => current ? { ...current, setup_required: false, setup_open: false, login_available: true } : current);
    } catch (cause) {
      setAuthError(cause instanceof Error ? cause.message : 'Owner setup failed.');
    } finally {
      setAuthBusy(false);
    }
  }

  async function handleLogout() {
    try {
      await api<void>('/auth/logout', { method: 'POST' });
      setUser(null);
      setDashboard(null);
      setGate('login');
      setAuthError(null);
      showToast('Signed out', 'success');
    } catch (cause) {
      showToast('Could not sign out', 'error', cause instanceof Error ? cause.message : 'Try again when the API is available.');
    }
  }

  async function handleRefresh() {
    if (gate !== 'ready') return;
    const refreshed = user && !user.must_change_password ? await loadDashboard(true) : true;
    setRefreshKey((key) => key + 1);
    showToast(refreshed ? 'Panel data refreshed' : 'Refresh failed', refreshed ? 'success' : 'error', refreshed ? 'Fresh data was returned by the API.' : 'The API could not return the latest panel data.');
  }

  function navigate(nextPage: PageKey) {
    if (user?.must_change_password && nextPage !== 'settings') return;
    setPage(nextPage);
  }

  if (gate === 'checking') return <LoadingScreen />;
  if (gate === 'error') return <ServiceScreen message={bootError} retry={() => void bootstrap()} health={health} />;
  if (gate === 'setup' || gate === 'login') {
    return <AuthPage mode={gate} authStatus={authStatus} health={health} busy={authBusy} error={authError} onLogin={handleLogin} onSetup={handleSetup} />;
  }
  if (!user) return <ServiceScreen message="The account session is no longer available. Sign in again." retry={() => void bootstrap()} health={health} />;

  let view;
  switch (page) {
    case 'overview':
      view = <OverviewPage username={user.username} data={dashboard} health={health} loading={dashboardLoading} error={dashboardError} onRefresh={() => void loadDashboard(true)} onNavigate={(target) => navigate(target)} />;
      break;
    case 'servers':
      view = <ServersPage refreshKey={refreshKey} />;
      break;
    case 'resources':
      view = <ResourcePage data={dashboard} health={health} />;
      break;
    case 'activity':
      view = <ActivityPage refreshKey={refreshKey} />;
      break;
    case 'settings':
      view = <SettingsPage user={user} theme={theme} onToggleTheme={() => setTheme((current) => current === 'dark' ? 'light' : 'dark')} onToast={showToast} onUserUpdated={setUser} />;
      break;
    case 'admin':
      view = user.role === 'owner' || user.role === 'admin'
        ? <AdminPage currentUser={user} refreshKey={refreshKey} onToast={showToast} />
        : <div className="permission-denied"><AlertTriangle size={18} /><div><strong>Admin permission required</strong><span>This account does not have access to the control center.</span></div><button className="button button-outline" onClick={() => navigate('overview')}>Return to overview <ArrowRight size={14} /></button></div>;
      break;
    default:
      view = <OverviewPage username={user.username} data={dashboard} health={health} loading={dashboardLoading} error={dashboardError} onRefresh={() => void loadDashboard(true)} onNavigate={(target) => navigate(target)} />;
  }

  return (
    <AppShell user={user} health={health} page={page} theme={theme} onNavigate={navigate} onToggleTheme={() => setTheme((current) => current === 'dark' ? 'light' : 'dark')} onLogout={() => void handleLogout()} onRefresh={() => void handleRefresh()} refreshing={dashboardLoading} toastItems={toastItems} dismissToast={dismissToast}>
      <motion.div key={page} initial={{ opacity: 0, y: 5 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.23 }}>
        {view}
      </motion.div>
    </AppShell>
  );
}
