import { useId } from 'react';
import { motion } from 'framer-motion';

export function BrandMark({ compact = false }: { compact?: boolean }) {
  const gradientId = useId().replace(/:/g, '');
  return (
    <div className={`brand-lockup${compact ? ' brand-lockup--compact' : ''}`}>
      <motion.div className="brand-mark" initial={{ opacity: 0, scale: 0.92 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 0.45 }} aria-hidden="true">
        <svg viewBox="0 0 46 46" role="img" aria-label="">
          <defs>
            <linearGradient id={gradientId} x1="5" y1="4" x2="39" y2="42" gradientUnits="userSpaceOnUse">
              <stop stopColor="#b4f9ff" />
              <stop offset="1" stopColor="#47c6d7" />
            </linearGradient>
          </defs>
          <path d="M7 8.5h13.3c5.1 0 8.3 2.8 8.3 7 0 2.6-1.3 4.5-3.6 5.7 3.4 1 5.3 3.3 5.3 6.7 0 5.2-3.8 8.1-9.6 8.1H7V8.5Z" fill="none" stroke={`url(#${gradientId})`} strokeWidth="3" strokeLinejoin="round" />
          <path d="m25.4 11 13.1 24M38.5 11l-13.1 24" stroke={`url(#${gradientId})`} strokeWidth="3.1" strokeLinecap="round" />
          <circle cx="36.8" cy="8.4" r="2.2" fill="#d7fbff" />
        </svg>
      </motion.div>
      <div className="brand-copy">
        <div className="brand-name">BHAVY <span>×</span> NIK</div>
        {!compact && <div className="brand-caption">CONTROL PLANE</div>}
      </div>
    </div>
  );
}
