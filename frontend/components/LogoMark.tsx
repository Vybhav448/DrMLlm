export function LogoMark() {
  return (
    <div className="relative flex h-8 w-8 items-center justify-center">
      <span className="absolute inset-0 rounded-xl bg-gradient-to-br from-cyan-400/80 via-indigo-400/70 to-slate-900/80 blur-[6px]" />
      <span className="absolute inset-[2px] rounded-[10px] bg-[var(--nav-bg)] ring-1 ring-cyan-400/40" />
      <svg
        width="18"
        height="18"
        viewBox="0 0 24 24"
        fill="none"
        aria-hidden="true"
        className="relative text-[color:var(--nav-text)]"
      >
        <path
          d="M4 12C4 7.6 7.6 4 12 4C16.4 4 20 7.6 20 12C20 16.4 16.4 20 12 20"
          stroke="currentColor"
          strokeWidth="1.7"
          strokeLinecap="round"
        />
        <path
          d="M12 8.5V15.5M8.5 12H15.5"
          stroke="currentColor"
          strokeWidth="1.7"
          strokeLinecap="round"
        />
      </svg>
    </div>
  );
}
