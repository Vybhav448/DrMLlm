export function EmptyState({
  title,
  description,
}: {
  title: string;
  description?: string;
}) {
  return (
    <div className="rounded-xl border border-dashed border-[color:var(--card-border)] bg-[var(--card-bg)] p-6 text-center">
      <div className="text-sm font-medium theme-subtitle">{title}</div>
      {description && <p className="mt-1 text-xs theme-muted">{description}</p>}
    </div>
  );
}
