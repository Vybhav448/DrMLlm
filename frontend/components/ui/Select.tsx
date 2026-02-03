import { cn } from '@/lib/utils';
import { forwardRef } from 'react';

export const Select = forwardRef<HTMLSelectElement, React.SelectHTMLAttributes<HTMLSelectElement>>(
  ({ className, ...props }, ref) => {
    return (
      <select
        ref={ref}
        className={cn(
          'w-full rounded-lg border border-[color:var(--input-border)] bg-[var(--input-bg)] px-3 py-2 text-sm text-[color:var(--input-text)] shadow-[0_1px_0_rgba(255,255,255,0.4)_inset] focus:border-cyan-300/80 focus:outline-none',
          className
        )}
        {...props}
      />
    );
  }
);
Select.displayName = 'Select';
