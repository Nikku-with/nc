import { Check, CircleAlert, CircleDot, CircleOff } from 'lucide-react';

export function StatusPill({ state, label }: { state: 'online' | 'warning' | 'offline' | 'neutral'; label: string }) {
  const Icon = state === 'online' ? Check : state === 'warning' ? CircleAlert : state === 'offline' ? CircleOff : CircleDot;
  return (
    <span className={`status-pill status-pill--${state}`}>
      <Icon size={12} strokeWidth={2.4} aria-hidden="true" />
      {label}
    </span>
  );
}
