import { useState, type FormEvent } from 'react';
import { CalendarDays, Check, Eye, EyeOff, KeyRound, LockKeyhole, MonitorCog, ShieldCheck, SunMoon, UserRound } from 'lucide-react';
import { api, jsonBody } from '../lib/api';
import { formatDate } from '../lib/format';
import type { Theme } from '../components/AppShell';
import type { User } from '../types';

export function SettingsPage({ user, theme, onToggleTheme, onToast, onUserUpdated }: {
  user: User;
  theme: Theme;
  onToggleTheme: () => void;
  onToast: (title: string, tone: 'success' | 'error' | 'info', message?: string) => void;
  onUserUpdated: (user: User) => void;
}) {
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [visible, setVisible] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function updatePassword(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    if (newPassword !== confirmPassword) {
      setError('The new passwords do not match.');
      return;
    }
    if (newPassword.length < 12) {
      setError('Use at least 12 characters for your new password.');
      return;
    }
    setSaving(true);
    try {
      await api<{ message: string }>('/auth/change-password', { method: 'POST', body: jsonBody({ current_password: currentPassword, new_password: newPassword }) });
      const result = await api<{ user: User }>('/auth/me');
      onUserUpdated(result.user);
      setCurrentPassword('');
      setNewPassword('');
      setConfirmPassword('');
      onToast('Password updated', 'success', 'Other active sessions have been signed out.');
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not update your password.');
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="page-stack">
      <section className="page-heading-row"><div><div className="eyebrow page-eyebrow"><span className="eyebrow-mark" /> ACCOUNT <span className="eyebrow-slash">/</span> PREFERENCES</div><h1>Account settings<span className="heading-period">.</span></h1><p className="page-subtitle">Manage your sign-in security and panel preferences.</p></div><div className="settings-saved-chip"><span className="footer-live-dot" /> Changes save securely</div></section>

      {user.must_change_password && <div className="inline-alert inline-alert--warning" role="alert"><LockKeyhole size={17} /><div><strong>Password change required</strong><span>Update the initial deployment password before using the rest of the control plane.</span></div></div>}

      <section className="settings-layout">
        <div className="settings-main-column">
          <div className="panel-card settings-card">
            <div className="settings-section-heading"><div className="settings-section-icon"><UserRound size={17} /></div><div><h2>Profile</h2><p>Your panel identity and access role.</p></div></div>
            <div className="profile-detail-grid"><div className="profile-detail"><span>USERNAME</span><strong>{user.username}</strong></div><div className="profile-detail"><span>ROLE</span><strong className={`role-text role-text--${user.role}`}>{user.role}</strong></div><div className="profile-detail"><span>ACCOUNT STATUS</span><strong className="status-text-active"><span />Active</strong></div><div className="profile-detail"><span>CREATED</span><strong>{formatDate(user.created_at)}</strong></div></div>
            <div className="profile-security-note"><ShieldCheck size={16} /><span>Passwords are hashed using Argon2id. Your session cookie is HttpOnly and scoped to this panel.</span></div>
          </div>

          <div className="panel-card settings-card password-settings-card">
            <div className="settings-section-heading"><div className="settings-section-icon settings-section-icon--mint"><KeyRound size={17} /></div><div><h2>Change password</h2><p>Use a unique password with at least 12 characters.</p></div></div>
            <form className="settings-form" onSubmit={updatePassword}>
              <label className="field-label" htmlFor="current-password">Current password</label>
              <div className="input-shell"><LockKeyhole size={16} /><input id="current-password" type={visible ? 'text' : 'password'} autoComplete="current-password" value={currentPassword} onChange={(event) => setCurrentPassword(event.target.value)} required maxLength={128} placeholder="Enter current password" /><button type="button" className="password-toggle" onClick={() => setVisible((value) => !value)} aria-label={visible ? 'Hide passwords' : 'Show passwords'}>{visible ? <EyeOff size={16} /> : <Eye size={16} />}</button></div>
              <div className="password-fields-row"><div><label className="field-label" htmlFor="new-password">New password</label><div className="input-shell"><KeyRound size={16} /><input id="new-password" type={visible ? 'text' : 'password'} autoComplete="new-password" value={newPassword} onChange={(event) => setNewPassword(event.target.value)} required minLength={12} maxLength={128} placeholder="At least 12 characters" /></div></div><div><label className="field-label" htmlFor="confirm-password">Confirm new password</label><div className="input-shell"><ShieldCheck size={16} /><input id="confirm-password" type={visible ? 'text' : 'password'} autoComplete="new-password" value={confirmPassword} onChange={(event) => setConfirmPassword(event.target.value)} required minLength={12} maxLength={128} placeholder="Enter it again" /></div></div></div>
              {error && <div className="form-error" role="alert">{error}</div>}
              <div className="settings-form-footer"><span><ShieldCheck size={14} /> Other active sessions are revoked after change.</span><button className="button button-primary" type="submit" disabled={saving}>{saving ? <span className="button-spinner" /> : <><Check size={15} /> Save new password</>}</button></div>
            </form>
          </div>
        </div>
        <aside className="settings-side-column">
          <div className="panel-card appearance-card"><div className="settings-section-heading"><div className="settings-section-icon settings-section-icon--blue"><SunMoon size={17} /></div><div><h2>Appearance</h2><p>Choose how your panel looks.</p></div></div><div className="theme-choice-row"><div className={`theme-preview theme-preview--dark${theme === 'dark' ? ' selected' : ''}`} aria-hidden="true"><div /><span /></div><div className="theme-choice-copy"><strong>{theme === 'dark' ? 'Dark theme' : 'Light theme'}</strong><span>Preference is stored on this device.</span></div><button className="button button-outline button-small" onClick={onToggleTheme}>{theme === 'dark' ? 'Switch to light' : 'Switch to dark'}</button></div></div>
          <div className="panel-card session-card"><div className="settings-section-heading"><div className="settings-section-icon"><MonitorCog size={17} /></div><div><h2>Session security</h2><p>Current sign-in protections.</p></div></div><div className="session-check-list"><div><span className="session-check"><Check size={12} /></span><span><strong>Secure session cookie</strong><small>HttpOnly · SameSite</small></span></div><div><span className="session-check"><Check size={12} /></span><span><strong>CSRF validation</strong><small>Required on state changes</small></span></div><div><span className="session-check"><Check size={12} /></span><span><strong>Session lifetime</strong><small>Configurable expiry · 24h default</small></span></div></div><div className="session-card-footer"><CalendarDays size={14} /><span>Session revocation is enforced on the API.</span></div></div>
        </aside>
      </section>
      <div className="scope-note"><span className="scope-note-icon"><KeyRound size={14} /></span><span>Never share your password or setup token. Panel support will not ask you for either.</span></div>
    </div>
  );
}
