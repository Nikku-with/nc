import { useEffect, useState, type FormEvent } from 'react';
import { AlertTriangle, Check, CircleUserRound, Plus, RefreshCw, Shield, ShieldAlert, Trash2, UserCheck, UserMinus, Users, X } from 'lucide-react';
import { api, jsonBody } from '../lib/api';
import { formatDate } from '../lib/format';
import type { User } from '../types';

interface UserListResult { items: User[]; total: number; }
type PendingAction = { kind: 'suspend' | 'restore' | 'delete'; user: User } | null;

export function AdminPage({ currentUser, refreshKey, onToast }: { currentUser: User; refreshKey: number; onToast: (title: string, tone: 'success' | 'error' | 'info', message?: string) => void }) {
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [createOpen, setCreateOpen] = useState(false);
  const [pending, setPending] = useState<PendingAction>(null);
  const [saving, setSaving] = useState(false);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState<'user' | 'admin'>('user');
  const [formError, setFormError] = useState<string | null>(null);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const result = await api<UserListResult>('/admin/users');
      setUsers(result.items);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not retrieve the user list.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { void load(); }, [refreshKey]);

  async function createAccount(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSaving(true);
    setFormError(null);
    try {
      await api<{ user: User }>('/admin/users', { method: 'POST', body: jsonBody({ username, password, role }) });
      setCreateOpen(false);
      setUsername('');
      setPassword('');
      setRole('user');
      onToast('Account created', 'success', 'The new user must set a new password on first sign-in.');
      await load();
    } catch (cause) {
      setFormError(cause instanceof Error ? cause.message : 'Could not create the account.');
    } finally {
      setSaving(false);
    }
  }

  async function applyAction() {
    if (!pending) return;
    setSaving(true);
    setError(null);
    try {
      if (pending.kind === 'delete') {
        await api<void>(`/admin/users/${pending.user.id}`, { method: 'DELETE' });
        onToast('Account deleted', 'success', `@${pending.user.username} and associated sessions were removed.`);
      } else {
        const isActive = pending.kind === 'restore';
        await api<{ user: User }>(`/admin/users/${pending.user.id}/status`, { method: 'PATCH', body: jsonBody({ is_active: isActive }) });
        onToast(isActive ? 'Account restored' : 'Account suspended', 'success', `@${pending.user.username} was ${isActive ? 'restored' : 'suspended'}.`);
      }
      setPending(null);
      await load();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'The account change failed.');
      setPending(null);
    } finally {
      setSaving(false);
    }
  }

  const canDelete = currentUser.role === 'owner';
  const activeCount = users.filter((user) => user.is_active).length;
  const adminCount = users.filter((user) => user.role === 'owner' || user.role === 'admin').length;

  return (
    <div className="page-stack">
      <section className="page-heading-row"><div><div className="eyebrow page-eyebrow"><span className="eyebrow-mark" /> ADMINISTRATION <span className="eyebrow-slash">/</span> ACCESS</div><h1>People & access<span className="heading-period">.</span></h1><p className="page-subtitle">Manage panel accounts with role-aware controls and protected owner access.</p></div><div className="heading-actions"><button className="button button-outline" onClick={() => void load()} disabled={loading}><RefreshCw size={15} className={loading ? 'spin-icon' : ''} /> Refresh</button><button className="button button-primary" onClick={() => { setFormError(null); setCreateOpen(true); }}><Plus size={16} /> Add user</button></div></section>

      <section className="admin-stats-grid"><div className="admin-stat"><span className="admin-stat-icon"><Users size={17} /></span><div><strong>{loading ? '—' : users.length}</strong><span>Total accounts</span></div></div><div className="admin-stat"><span className="admin-stat-icon admin-stat-icon--mint"><UserCheck size={17} /></span><div><strong>{loading ? '—' : activeCount}</strong><span>Active accounts</span></div></div><div className="admin-stat"><span className="admin-stat-icon admin-stat-icon--blue"><Shield size={17} /></span><div><strong>{loading ? '—' : adminCount}</strong><span>Privileged roles</span></div></div><div className="admin-stat admin-stat--guard"><span className="admin-stat-icon admin-stat-icon--amber"><ShieldAlert size={17} /></span><div><strong>Owner protected</strong><span>Cannot be removed or suspended</span></div></div></section>

      <section className="panel-card users-card">
        <div className="users-table-heading"><div><div className="panel-kicker"><CircleUserRound size={13} /> ACCOUNT DIRECTORY</div><h2>Panel users <span>{users.length}</span></h2></div><span className="role-note"><Shield size={14} /> Owner controls are restricted</span></div>
        {error && <div className="inline-alert inline-alert--error" role="alert"><AlertTriangle size={17} /><div><strong>Could not complete request</strong><span>{error}</span></div><button onClick={() => void load()}>Retry</button></div>}
        {loading ? <div className="table-loading"><span className="button-spinner" /> Loading accounts…</div> : users.length === 0 ? <div className="audit-empty"><div className="empty-hex"><Users size={23} /></div><h3>No accounts found</h3><p>The account directory returned no records.</p></div> : <div className="table-scroll"><table className="data-table users-table"><thead><tr><th>Account</th><th>Role</th><th>Status</th><th>Joined</th><th className="actions-col">Access actions</th></tr></thead><tbody>{users.map((user) => {
          const protectedOwner = user.role === 'owner';
          const isSelf = user.id === currentUser.id;
          const canManage = !protectedOwner && !isSelf && (currentUser.role === 'owner' || user.role === 'user');
          return <tr key={user.id}>
            <td><div className="user-table-cell"><span className={`table-avatar${protectedOwner ? ' table-avatar--owner' : ''}`}>{user.username.slice(0, 1).toUpperCase()}</span><span><strong>{user.username}{isSelf && <em>you</em>}</strong><small>{user.id.slice(0, 8)}…</small></span></div></td>
            <td><span className={`role-chip role-chip--${user.role}`}>{protectedOwner && <Shield size={11} />}{user.role}</span></td>
            <td><span className={`account-state${user.is_active ? ' is-active' : ' is-suspended'}`}><span />{user.is_active ? 'Active' : 'Suspended'}{user.must_change_password && <small> · password reset required</small>}</span></td>
            <td>{formatDate(user.created_at)}</td>
            <td className="actions-col">{protectedOwner ? <span className="protected-label"><Shield size={13} /> Protected</span> : canManage ? <div className="user-actions"><button className={`table-action${user.is_active ? ' table-action--warning' : ' table-action--positive'}`} onClick={() => setPending({ kind: user.is_active ? 'suspend' : 'restore', user })} aria-label={`${user.is_active ? 'Suspend' : 'Restore'} ${user.username}`} title={user.is_active ? 'Suspend user' : 'Restore user'}>{user.is_active ? <UserMinus size={15} /> : <UserCheck size={15} />}</button>{canDelete && <button className="table-action table-action--danger" onClick={() => setPending({ kind: 'delete', user })} aria-label={`Delete ${user.username}`} title="Delete account"><Trash2 size={15} /></button>}</div> : <span className="protected-label">No actions</span>}</td>
          </tr>;
        })}</tbody></table></div>}
        <div className="users-card-footer"><span><span className="footer-live-dot" /> Changes are recorded in the audit trail.</span><span>Role scope: <strong>{currentUser.role}</strong></span></div>
      </section>

      {createOpen && <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget && !saving) setCreateOpen(false); }}><section className="dialog-card" role="dialog" aria-modal="true" aria-labelledby="create-user-title"><div className="dialog-heading"><span className="dialog-icon"><Users size={18} /></span><button className="icon-button" onClick={() => setCreateOpen(false)} aria-label="Close" disabled={saving}><X size={17} /></button></div><div className="dialog-title"><div className="panel-kicker">NEW PANEL ACCOUNT</div><h2 id="create-user-title">Add a user</h2><p>New accounts are required to change this temporary password at first sign-in.</p></div><form className="dialog-form" onSubmit={createAccount}><label className="field-label" htmlFor="new-user-name">Username</label><input id="new-user-name" className="text-input" value={username} onChange={(event) => setUsername(event.target.value)} autoComplete="off" autoCapitalize="none" minLength={3} maxLength={32} pattern="[A-Za-z0-9_.-]{3,32}" placeholder="e.g. alex_ops" required /><label className="field-label" htmlFor="new-user-password">Temporary password</label><input id="new-user-password" className="text-input" type="password" value={password} onChange={(event) => setPassword(event.target.value)} autoComplete="new-password" minLength={12} maxLength={128} placeholder="At least 12 characters" required /><label className="field-label" htmlFor="new-user-role">Access role</label><select id="new-user-role" className="text-input select-input" value={role} onChange={(event) => setRole(event.target.value as 'user' | 'admin')}><option value="user">User · own servers only</option>{currentUser.role === 'owner' && <option value="admin">Admin · panel operations</option>}</select>{formError && <div className="form-error" role="alert">{formError}</div>}<div className="dialog-actions"><button className="button button-outline" type="button" onClick={() => setCreateOpen(false)} disabled={saving}>Cancel</button><button className="button button-primary" type="submit" disabled={saving}>{saving ? <span className="button-spinner" /> : <><Plus size={15} /> Create account</>}</button></div></form></section></div>}

      {pending && <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget && !saving) setPending(null); }}><section className="dialog-card dialog-card--confirm" role="alertdialog" aria-modal="true" aria-labelledby="confirm-action-title"><div className="dialog-heading"><span className={`dialog-icon${pending.kind === 'delete' ? ' dialog-icon--danger' : ' dialog-icon--warning'}`}>{pending.kind === 'delete' ? <Trash2 size={18} /> : pending.kind === 'suspend' ? <UserMinus size={18} /> : <UserCheck size={18} />}</span><button className="icon-button" onClick={() => setPending(null)} aria-label="Cancel" disabled={saving}><X size={17} /></button></div><div className="dialog-title"><div className="panel-kicker">CONFIRM ACCOUNT CHANGE</div><h2 id="confirm-action-title">{pending.kind === 'delete' ? 'Delete this account?' : pending.kind === 'suspend' ? 'Suspend this account?' : 'Restore this account?'}</h2><p>{pending.kind === 'delete' ? `@${pending.user.username} will lose access and their panel account will be permanently removed. This cannot be undone.` : pending.kind === 'suspend' ? `@${pending.user.username} will be signed out immediately and blocked from signing in.` : `@${pending.user.username} will be able to sign in again.`}</p></div><div className="dialog-actions"><button className="button button-outline" onClick={() => setPending(null)} disabled={saving}>Cancel</button><button className={`button ${pending.kind === 'delete' ? 'button-danger' : 'button-primary'}`} onClick={() => void applyAction()} disabled={saving}>{saving ? <span className="button-spinner" /> : pending.kind === 'delete' ? <><Trash2 size={15} /> Delete account</> : pending.kind === 'suspend' ? <><UserMinus size={15} /> Suspend account</> : <><Check size={15} /> Restore account</>}</button></div></section></div>}
    </div>
  );
}
