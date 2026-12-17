import { useState, type ReactNode } from 'react';
import { Activity, Archive, Bell, Bot, Boxes, CalendarClock, ChevronDown, ChevronLeft, Command, Database, FolderOpen, Gauge, LayoutDashboard, LockKeyhole, LogOut, Menu, Moon, Network, Package, PlaySquare, RefreshCw, Settings2, Shield, Sun, TerminalSquare, X } from 'lucide-react';
import { BrandMark } from './BrandMark';
import { StatusPill } from './StatusPill';
import { ToastViewport, type ToastItem } from './Toast';
import type { HealthStatus, User } from '../types';

export type PageKey = 'overview' | 'servers' | 'resources' | 'activity' | 'settings' | 'admin';
export type Theme = 'dark' | 'light';

interface AppShellProps {
  user: User;
  health: HealthStatus | null;
  page: PageKey;
  theme: Theme;
  onNavigate: (page: PageKey) => void;
  onToggleTheme: () => void;
  onLogout: () => void;
  onRefresh: () => void;
  refreshing: boolean;
  toastItems: ToastItem[];
  dismissToast: (id: number) => void;
  children: ReactNode;
}

type NavigationItem = {
  key: PageKey | `disabled-${string}`;
  label: string;
  icon: typeof LayoutDashboard;
  enabled?: boolean;
  adminOnly?: boolean;
  hint?: string;
};

type NavigationGroup = { label: string; items: NavigationItem[] };

const navigation: NavigationGroup[] = [
  { label: 'Workspace', items: [
    { key: 'overview', label: 'Overview', icon: LayoutDashboard, enabled: true },
    { key: 'servers', label: 'My servers', icon: Boxes, enabled: true },
    { key: 'disabled-create', label: 'Create server', icon: PlaySquare, hint: 'Runtime required' },
  ] },
  { label: 'Server tools', items: [
    { key: 'disabled-files', label: 'File manager', icon: FolderOpen, hint: 'Next milestone' },
    { key: 'disabled-console', label: 'Live console', icon: TerminalSquare, hint: 'Next milestone' },
    { key: 'disabled-ai', label: 'AI assistant', icon: Bot, hint: 'Gemini setup' },
    { key: 'disabled-packages', label: 'Package manager', icon: Package, hint: 'Next milestone' },
    { key: 'disabled-startup', label: 'Startup manager', icon: Command, hint: 'Next milestone' },
    { key: 'disabled-env', label: 'Environment', icon: LockKeyhole, hint: 'Next milestone' },
  ] },
  { label: 'Operations', items: [
    { key: 'disabled-databases', label: 'Databases', icon: Database, hint: 'Next milestone' },
    { key: 'disabled-backups', label: 'Backups', icon: Archive, hint: 'Next milestone' },
    { key: 'disabled-schedules', label: 'Schedules', icon: CalendarClock, hint: 'Next milestone' },
    { key: 'disabled-network', label: 'Network', icon: Network, hint: 'Next milestone' },
    { key: 'resources', label: 'Resource monitor', icon: Gauge, enabled: true },
    { key: 'activity', label: 'Activity logs', icon: Activity, enabled: true },
    { key: 'disabled-notifications', label: 'Notifications', icon: Bell, hint: 'Next milestone' },
  ] },
  { label: 'Account', items: [
    { key: 'settings', label: 'Account settings', icon: Settings2, enabled: true },
    { key: 'admin', label: 'Admin control center', icon: Shield, enabled: true, adminOnly: true },
  ] },
];

const pageTitles: Record<PageKey, { title: string; section: string }> = {
  overview: { title: 'Overview', section: 'WORKSPACE' },
  servers: { title: 'My servers', section: 'WORKSPACE' },
  resources: { title: 'Resource monitor', section: 'OPERATIONS' },
  activity: { title: 'Activity logs', section: 'OPERATIONS' },
  settings: { title: 'Account settings', section: 'ACCOUNT' },
  admin: { title: 'Admin control center', section: 'ADMINISTRATION' },
};

export function AppShell({ user, health, page, theme, onNavigate, onToggleTheme, onLogout, onRefresh, refreshing, toastItems, dismissToast, children }: AppShellProps) {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const activeTitle = pageTitles[page];
  const online = health?.status === 'ok';

  function goTo(nextPage: PageKey) {
    onNavigate(nextPage);
    setMobileOpen(false);
    setProfileOpen(false);
  }

  return (
    <div className={`app-shell theme-${theme}`}>
      <div className={`sidebar-backdrop${mobileOpen ? ' is-visible' : ''}`} onClick={() => setMobileOpen(false)} aria-hidden="true" />
      <aside className={`sidebar${mobileOpen ? ' sidebar--open' : ''}`} aria-label="Main navigation">
        <div className="sidebar-brand-row">
          <button className="brand-button" onClick={() => goTo('overview')} aria-label="BHAVY X NIK overview"><BrandMark /></button>
          <button className="sidebar-collapse" aria-label="Close navigation" onClick={() => setMobileOpen(false)}><X size={17} /></button>
        </div>
        <div className="sidebar-divider" />
        <div className="workspace-switcher">
          <div className="workspace-avatar">N</div>
          <div className="workspace-copy"><span>Panel workspace</span><small>Private control plane</small></div>
          <ChevronDown size={14} className="workspace-chevron" />
        </div>
        <nav className="primary-nav">
          {navigation.map((group) => {
            const visibleItems = group.items.filter((item) => !item.adminOnly || user.role === 'owner' || user.role === 'admin');
            return (
              <div className="nav-group" key={group.label}>
                <div className="nav-group-label">{group.label}</div>
                {visibleItems.map((item) => {
                  const enabled = item.enabled === true;
                  const isActive = enabled && item.key === page;
                  const Icon = item.icon;
                  if (!enabled) {
                    return <div className="nav-item nav-item--disabled" key={item.key} aria-disabled="true" title={`${item.hint}: this feature is not enabled yet`}>
                      <Icon size={17} strokeWidth={1.8} /><span>{item.label}</span><span className="nav-lock"><LockKeyhole size={11} /></span>
                    </div>;
                  }
                  return <button className={`nav-item${isActive ? ' is-active' : ''}`} key={item.key} onClick={() => goTo(item.key as PageKey)} aria-current={isActive ? 'page' : undefined}>
                    <Icon size={17} strokeWidth={isActive ? 2 : 1.8} /><span>{item.label}</span>{isActive && <span className="nav-active-dot" />}
                  </button>;
                })}
              </div>
            );
          })}
        </nav>
        <div className="sidebar-spacer" />
        <div className="sidebar-runtime-card">
          <div className="runtime-card-heading"><span className={`runtime-signal${online ? ' is-online' : ''}`} /><span>CONTROL PLANE</span><span className="runtime-card-state">{online ? 'READY' : 'CHECK'}</span></div>
          <p>{online ? 'Core services are responding.' : 'Some services need attention.'}</p>
        </div>
        <div className="sidebar-user">
          <div className="user-avatar">{user.username.slice(0, 1).toUpperCase()}</div>
          <div className="user-identity"><strong>{user.username}</strong><span>{user.role}</span></div>
          <button className="icon-button logout-button" onClick={onLogout} aria-label="Sign out" title="Sign out"><LogOut size={16} /></button>
        </div>
      </aside>

      <div className="app-main">
        <header className="topbar">
          <button className="mobile-menu icon-button" onClick={() => setMobileOpen(true)} aria-label="Open navigation"><Menu size={19} /></button>
          <div className="page-crumb"><span>{activeTitle.section}</span><ChevronLeft size={12} className="crumb-slash" /><strong>{activeTitle.title}</strong></div>
          <div className="topbar-actions">
            <StatusPill state={online ? 'online' : health?.status === 'degraded' ? 'warning' : 'neutral'} label={online ? 'Panel healthy' : health?.status === 'degraded' ? 'Attention' : 'Checking'} />
            <div className="topbar-divider" />
            <button className="icon-button theme-toggle" onClick={onToggleTheme} aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`} title={`Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`}>
              {theme === 'dark' ? <Sun size={17} /> : <Moon size={17} />}
            </button>
            <button className={`topbar-profile${profileOpen ? ' is-open' : ''}`} onClick={() => setProfileOpen((value) => !value)} aria-expanded={profileOpen} aria-haspopup="menu">
              <span className="topbar-avatar">{user.username.slice(0, 1).toUpperCase()}</span><span className="topbar-profile-name">{user.username}</span><ChevronDown size={14} />
            </button>
            {profileOpen && <div className="profile-menu" role="menu">
              <div className="profile-menu-heading"><strong>{user.username}</strong><span>{user.role} account</span></div>
              <button role="menuitem" onClick={() => goTo('settings')}><Settings2 size={15} /> Account settings</button>
              <button role="menuitem" onClick={() => { setProfileOpen(false); onRefresh(); }}><RefreshCw size={15} /> Refresh panel data</button>
              <button role="menuitem" className="profile-logout" onClick={onLogout}><LogOut size={15} /> Sign out</button>
            </div>}
          </div>
        </header>
        <main className="page-content" id="main-content" tabIndex={-1}>
          {user.must_change_password && <div className="password-required-banner"><LockKeyhole size={16} /><span>Change your initial password to unlock the full control plane.</span><button onClick={() => goTo('settings')}>Update password <ChevronDown size={14} /></button></div>}
          {children}
        </main>
        <footer className="app-footer"><span>BHAVY X NIK <span className="footer-separator">/</span> CONTROL PLANE</span><span>SESSION PROTECTED <span className="footer-live-dot" /></span></footer>
      </div>
      {refreshing && <div className="refresh-indicator" role="status"><span className="button-spinner" /> Syncing live data…</div>}
      <ToastViewport items={toastItems} dismiss={dismissToast} />
    </div>
  );
}
