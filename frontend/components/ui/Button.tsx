import { cn } from '@/lib/utils';

type ButtonProps = React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: 'primary' | 'secondary' | 'ghost';
  size?: 'sm' | 'md';
};

export function Button({
  className,
  variant = 'primary',
  size = 'md',
  ...props
}: ButtonProps) {
  const base =
    'inline-flex items-center justify-center rounded-lg font-medium transition focus:outline-none focus:ring-2 focus:ring-cyan-400/40 disabled:opacity-50 disabled:cursor-not-allowed';
  const variants = {
    primary:
      'bg-[var(--btn-primary-bg)] text-[color:var(--btn-primary-text)] shadow-[var(--btn-primary-shadow)] ring-1 ring-[color:var(--btn-primary-border)] hover:brightness-110',
    secondary:
      'border border-[color:var(--btn-secondary-border)] bg-[var(--btn-secondary-bg)] text-[color:var(--btn-secondary-text)] hover:brightness-105',
    ghost: 'text-[color:var(--text-secondary)] hover:bg-[color:var(--nav-link-hover-bg)]',
  };
  const sizes = {
    sm: 'px-3 py-1.5 text-sm',
    md: 'px-4 py-2 text-sm',
  };

  return (
    <button
      className={cn(base, variants[variant], sizes[size], className)}
      {...props}
    />
  );
}
