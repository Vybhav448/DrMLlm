import { cn } from '@/lib/utils';

export function Input({ className, ...props }: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      className={cn(
        'w-full rounded-lg border border-[color:var(--input-border)] bg-[var(--input-bg)] px-3 py-2 text-sm text-[color:var(--input-text)] placeholder:text-[color:var(--input-placeholder)] shadow-[0_1px_0_rgba(255,255,255,0.4)_inset] focus:border-cyan-300/80 focus:outline-none',
        className
      )}
      {...props}
    />
  );
}
