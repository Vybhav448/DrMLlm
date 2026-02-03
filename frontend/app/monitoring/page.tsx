// Monitoring page
'use client';

import { SectionHeader } from '@/components/ui/SectionHeader';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card';

export default function MonitoringPage() {
  const grafanaUrl = process.env.NEXT_PUBLIC_GRAFANA_URL || 'http://localhost:3001';
  const prometheusUrl = process.env.NEXT_PUBLIC_PROMETHEUS_URL || 'http://localhost:9090';

  return (
    <div className="space-y-8">
      <SectionHeader title="Monitoring" description="System metrics, logs, and traces." />

      <div className="grid gap-6 md:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle>Grafana</CardTitle>
          </CardHeader>
          <CardContent className="text-sm theme-subtitle space-y-3">
            <p>Dashboards for metrics and performance.</p>
            <a
              href={grafanaUrl}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center rounded-md bg-[var(--btn-primary-bg)] px-4 py-2 text-sm font-medium text-[color:var(--btn-primary-text)] ring-1 ring-[color:var(--btn-primary-border)] shadow-[var(--btn-primary-shadow)]"
            >
              Open Grafana
            </a>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Prometheus</CardTitle>
          </CardHeader>
          <CardContent className="text-sm theme-subtitle space-y-3">
            <p>Raw metrics collection and queries.</p>
            <a
              href={prometheusUrl}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center rounded-md border border-[color:var(--btn-secondary-border)] bg-[var(--btn-secondary-bg)] px-4 py-2 text-sm font-medium text-[color:var(--btn-secondary-text)]"
            >
              Open Prometheus
            </a>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>API Metrics</CardTitle>
          </CardHeader>
          <CardContent className="text-sm theme-subtitle space-y-3">
            <p>Exported metrics endpoint.</p>
            <a
              href="http://localhost:8000/metrics"
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center rounded-md border border-[color:var(--btn-secondary-border)] bg-[var(--btn-secondary-bg)] px-4 py-2 text-sm font-medium text-[color:var(--btn-secondary-text)]"
            >
              View /metrics
            </a>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
