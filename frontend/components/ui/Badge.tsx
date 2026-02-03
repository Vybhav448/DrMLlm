import { cn } from '@/lib/utils';

type BadgeProps = React.HTMLAttributes<HTMLSpanElement> & {
  tone?: 'default' | 'success' | 'warning' | 'danger';
};

export function Badge({ className, tone = 'default', ...props }: BadgeProps) {
  const tones = {
    default:
      'border border-[color:var(--badge-default-border)] bg-[var(--badge-default-bg)] text-[color:var(--badge-default-text)]',
    success:
      'border border-[color:var(--badge-success-border)] bg-[var(--badge-success-bg)] text-emerald-700 shadow-[0_0_14px_-10px_rgba(16,185,129,0.8)]',
    warning:
      'border border-[color:var(--badge-warning-border)] bg-[var(--badge-warning-bg)] text-amber-700 shadow-[0_0_14px_-10px_rgba(245,158,11,0.8)]',
    danger:
      'border border-[color:var(--badge-danger-border)] bg-[var(--badge-danger-bg)] text-rose-700 shadow-[0_0_14px_-10px_rgba(244,63,94,0.8)]',
  };

  return (
    <span
      className={cn(
        'rounded-full px-2.5 py-1 text-xs font-medium backdrop-blur',
        tones[tone],
        className
      )}
      {...props}
    />
  );
}
