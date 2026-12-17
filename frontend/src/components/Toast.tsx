import { AnimatePresence, motion } from 'framer-motion';
import { AlertCircle, CheckCircle2, Info, X } from 'lucide-react';

export type ToastItem = {
  id: number;
  title: string;
  message?: string;
  tone: 'success' | 'error' | 'info';
};

export function ToastViewport({ items, dismiss }: { items: ToastItem[]; dismiss: (id: number) => void }) {
  return (
    <div className="toast-viewport" aria-live="polite" aria-relevant="additions text">
      <AnimatePresence initial={false}>
        {items.map((item) => {
          const Icon = item.tone === 'success' ? CheckCircle2 : item.tone === 'error' ? AlertCircle : Info;
          return (
            <motion.div
              key={item.id}
              className={`toast toast--${item.tone}`}
              initial={{ opacity: 0, y: 12, scale: 0.98 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 8, scale: 0.98 }}
              role={item.tone === 'error' ? 'alert' : 'status'}
            >
              <Icon size={18} aria-hidden="true" />
              <div className="toast-copy"><strong>{item.title}</strong>{item.message && <span>{item.message}</span>}</div>
              <button className="icon-button toast-close" onClick={() => dismiss(item.id)} aria-label="Dismiss notification"><X size={15} /></button>
            </motion.div>
          );
        })}
      </AnimatePresence>
    </div>
  );
}
