'use client';

import { useEffect, useState } from 'react';

type ThemeMode = 'light' | 'dark';

export function ThemeToggle() {
  const [mode, setMode] = useState<ThemeMode>('light');

  useEffect(() => {
    const stored = window.localStorage.getItem('drmlm-theme') as ThemeMode | null;
    const preferred = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    const initial = stored || preferred;
    setMode(initial);
    document.documentElement.setAttribute('data-theme', initial);
  }, []);

  const toggle = () => {
    const next = mode === 'dark' ? 'light' : 'dark';
    setMode(next);
    document.documentElement.setAttribute('data-theme', next);
    window.localStorage.setItem('drmlm-theme', next);
  };

  return (
    <button
      type="button"
      onClick={toggle}
      aria-label={mode === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}
      title={mode === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}
      className="flex h-9 w-9 items-center justify-center rounded-full border border-[color:var(--toggle-border)] bg-[var(--toggle-bg)] text-[color:var(--toggle-text)] transition hover:brightness-110"
    >
      {mode === 'dark' ? (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <circle cx="12" cy="12" r="5" stroke="currentColor" strokeWidth="1.5" />
          <path
            d="M12 3V5.5M12 18.5V21M3 12H5.5M18.5 12H21M5.2 5.2L7 7M17 17L18.8 18.8M5.2 18.8L7 17M17 7L18.8 5.2"
            stroke="currentColor"
            strokeWidth="1.5"
            strokeLinecap="round"
          />
        </svg>
      ) : (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <path
            d="M20.5 14.5C19.2 15.3 17.7 15.8 16 15.8C11.6 15.8 8.2 12.4 8.2 8C8.2 6.3 8.7 4.8 9.5 3.5C6.2 4.7 3.8 7.8 3.8 11.5C3.8 16.3 7.7 20.2 12.5 20.2C16.2 20.2 19.3 17.8 20.5 14.5Z"
            stroke="currentColor"
            strokeWidth="1.5"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      )}
    </button>
  );
}
