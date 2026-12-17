import { useState, type FormEvent } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { ArrowRight, Eye, EyeOff, Fingerprint, LockKeyhole, ShieldCheck, Sparkles, UserRound } from 'lucide-react';
import { BrandMark } from '../components/BrandMark';
import type { AuthStatus, HealthStatus } from '../types';

export interface AuthPageProps {
  mode: 'login' | 'setup';
  authStatus: AuthStatus | null;
  health: HealthStatus | null;
  busy: boolean;
  error: string | null;
  onLogin: (username: string, password: string) => Promise<void>;
  onSetup: (username: string, password: string, setupToken: string) => Promise<void>;
}

export function AuthPage({ mode, authStatus, health, busy, error, onLogin, onSetup }: AuthPageProps) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [confirmation, setConfirmation] = useState('');
  const [setupToken, setSetupToken] = useState('');
  const [visible, setVisible] = useState(false);
  const [localError, setLocalError] = useState<string | null>(null);
  const setupLocked = mode === 'setup' && authStatus?.setup_open === false;

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLocalError(null);
    if (mode === 'setup') {
      if (password !== confirmation) {
        setLocalError('Those passwords do not match.');
        return;
      }
      if (password.length < 12) {
        setLocalError('Use at least 12 characters for your owner password.');
        return;
      }
      await onSetup(username, password, setupToken);
      return;
    }
    await onLogin(username, password);
  }

  const serviceOnline = health?.status === 'ok';

  return (
    <main className="auth-screen">
      <div className="auth-grid-glow" aria-hidden="true" />
      <header className="auth-brand"><BrandMark /></header>
      <section className="auth-layout">
        <motion.div className="auth-story" initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.55 }}>
          <div className="eyebrow"><span className="eyebrow-mark" /> PRIVATE INFRASTRUCTURE · BUILT WITH INTENT</div>
          <h1>Command your<br /><span>next chapter.</span></h1>
          <p className="auth-intro">A secure home for your bots, runtimes and the work behind them. Designed around control, clarity and calm.</p>
          <div className="auth-feature-list">
            <div className="auth-feature"><span className="feature-icon"><ShieldCheck size={17} /></span><span><strong>Owner-first security</strong><small>Argon2id passwords · session controls</small></span></div>
            <div className="auth-feature"><span className="feature-icon"><Fingerprint size={17} /></span><span><strong>Private by default</strong><small>Same-origin API · protected sessions</small></span></div>
            <div className="auth-feature"><span className="feature-icon"><Sparkles size={17} /></span><span><strong>Built to grow</strong><small>Modular control plane for your stack</small></span></div>
          </div>
          <div className="auth-footnote"><span className={`health-dot${serviceOnline ? ' is-online' : ''}`} />
            {health ? (serviceOnline ? 'Control plane reachable' : 'Control plane needs attention') : 'Checking control plane'}
            <span className="footnote-separator">·</span> {health?.database === 'connected' ? 'Database connected' : 'Database status pending'}
          </div>
        </motion.div>

        <motion.div className="auth-card-wrap" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.12, duration: 0.5 }}>
          <div className="auth-card-orbit orbit-one" aria-hidden="true" />
          <div className="auth-card-orbit orbit-two" aria-hidden="true" />
          <div className="auth-card">
            <div className="auth-card-topline"><div className="auth-card-icon"><LockKeyhole size={18} /></div><span className="secure-label"><span className="secure-indicator" /> SECURE ACCESS</span></div>
            <AnimatePresence mode="wait">
              <motion.div key={mode} initial={{ opacity: 0, x: 7 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -7 }} transition={{ duration: 0.2 }}>
                <div className="auth-card-heading">
                  <div className="auth-kicker">{mode === 'setup' ? 'FIRST-RUN CONFIGURATION' : 'WELCOME BACK'}</div>
                  <h2>{mode === 'setup' ? 'Create your owner account' : 'Sign in to your panel'}</h2>
                  <p>{mode === 'setup' ? 'This one-time account has full control of the panel.' : 'Enter your credentials to continue.'}</p>
                </div>

                {setupLocked ? (
                  <div className="setup-locked" role="status">
                    <div className="locked-icon"><LockKeyhole size={18} /></div>
                    <strong>Owner setup is locked</strong>
                    <p>Set <code>OWNER_SETUP_TOKEN</code> on the API, or provide the deployment-time owner credentials, then restart the service.</p>
                    <p className="locked-note">The panel will not accept a public first-owner claim in production.</p>
                  </div>
                ) : (
                  <form className="auth-form" onSubmit={submit}>
                    <label className="field-label" htmlFor="auth-username">Username</label>
                    <div className="input-shell">
                      <UserRound size={16} aria-hidden="true" />
                      <input id="auth-username" name="username" autoComplete="username" autoCapitalize="none" spellCheck={false} value={username} onChange={(event) => setUsername(event.target.value)} placeholder="Your username" required minLength={mode === 'setup' ? 3 : 1} maxLength={32} />
                    </div>
                    <label className="field-label" htmlFor="auth-password">Password</label>
                    <div className="input-shell">
                      <LockKeyhole size={16} aria-hidden="true" />
                      <input id="auth-password" name="password" type={visible ? 'text' : 'password'} autoComplete={mode === 'setup' ? 'new-password' : 'current-password'} value={password} onChange={(event) => setPassword(event.target.value)} placeholder={mode === 'setup' ? 'At least 12 characters' : 'Enter your password'} required minLength={mode === 'setup' ? 12 : 1} maxLength={128} />
                      <button className="password-toggle" type="button" onClick={() => setVisible((current) => !current)} aria-label={visible ? 'Hide password' : 'Show password'}>{visible ? <EyeOff size={16} /> : <Eye size={16} />}</button>
                    </div>
                    {mode === 'setup' && <>
                      <label className="field-label" htmlFor="auth-confirm">Confirm password</label>
                      <div className="input-shell">
                        <ShieldCheck size={16} aria-hidden="true" />
                        <input id="auth-confirm" name="confirmation" type={visible ? 'text' : 'password'} autoComplete="new-password" value={confirmation} onChange={(event) => setConfirmation(event.target.value)} placeholder="Enter it again" required minLength={12} maxLength={128} />
                      </div>
                      {authStatus?.setup_token_required && <>
                        <label className="field-label" htmlFor="setup-token">One-time setup token</label>
                        <div className="input-shell">
                          <Fingerprint size={16} aria-hidden="true" />
                          <input id="setup-token" name="setup-token" type="password" autoComplete="off" value={setupToken} onChange={(event) => setSetupToken(event.target.value)} placeholder="From your deployment environment" required />
                        </div>
                      </>}
                      <div className="password-hint"><span className="hint-dot" /> Use a unique password with 12 or more characters.</div>
                    </>}
                    {(localError || error) && <div className="form-error" role="alert">{localError || error}</div>}
                    <button className="button button-primary auth-submit" type="submit" disabled={busy}>
                      {busy ? <span className="button-spinner" /> : <>{mode === 'setup' ? 'Create owner account' : 'Sign in'} <ArrowRight size={16} /></>}
                    </button>
                    <div className="auth-form-note"><ShieldCheck size={14} /> Protected with a secure, HttpOnly session.</div>
                  </form>
                )}
              </motion.div>
            </AnimatePresence>
          </div>
        </motion.div>
      </section>
      <footer className="auth-footer"><span>© {new Date().getFullYear()} BHAVY X NIK</span><span>CONTROL · PROTECT · BUILD</span></footer>
    </main>
  );
}
