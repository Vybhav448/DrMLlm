import { Card, CardHeader, CardContent, CardTitle, CardDescription } from './Card';

export function StatCard({
  title,
  value,
  description,
}: {
  title: string;
  value: string | number;
  description?: string;
}) {
  return (
    <Card className="theme-gradient-cyan">
      <CardHeader>
        <CardDescription>{title}</CardDescription>
        <CardTitle className="text-3xl font-semibold">{value}</CardTitle>
      </CardHeader>
      {description && <CardContent className="pt-0 text-xs theme-muted">{description}</CardContent>}
    </Card>
  );
}
