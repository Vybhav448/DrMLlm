import { cn } from '@/lib/utils';

export function SectionHeader({
  title,
  description,
  action,
  className,
}: {
  title: string;
  description?: string;
  action?: React.ReactNode;
  className?: string;
}) {
  return (
    <div className={cn('flex items-start justify-between gap-6', className)}>
      <div>
        <h2 className="text-2xl font-semibold theme-title">{title}</h2>
        {description && <p className="text-sm theme-subtitle mt-1">{description}</p>}
      </div>
      {action}
    </div>
  );
}
