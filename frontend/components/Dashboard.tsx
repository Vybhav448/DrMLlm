// Main dashboard component
'use client';

import { useEffect, useState } from 'react';
import { useAppStore } from '@/lib/store';
import { apiClient } from '@/lib/api';
import { StatCard } from '@/components/ui/StatCard';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/Card';
import Link from 'next/link';

export function Dashboard() {
  const { currentTenant } = useAppStore();
  const [stats, setStats] = useState({
    datasets: 0,
    models: 0,
    deployments: 0,
    experiments: 0,
    trainingJobs: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (currentTenant) {
      loadStats();
    }
  }, [currentTenant]);

  const loadStats = async () => {
    try {
      setLoading(true);
      const [datasets, models, deployments, experiments, trainingJobs] = await Promise.all([
        apiClient.getDatasets().catch(() => []),
        apiClient.getModels().catch(() => []),
        apiClient.getDeployments().catch(() => []),
        apiClient.getExperiments().catch(() => []),
        apiClient.getTrainingJobs().catch(() => []),
      ]);

      setStats({
        datasets: datasets.length || 0,
        models: models.length || 0,
        deployments: deployments.length || 0,
        experiments: experiments.length || 0,
        trainingJobs: trainingJobs.length || 0,
      });
    } catch (error) {
      console.error('Failed to load stats:', error);
    } finally {
      setLoading(false);
    }
  };

  if (!currentTenant) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Welcome to DrMLlm</CardTitle>
          <CardDescription>Select a tenant in the top bar to continue.</CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm theme-subtitle">
            DrMLlm is a sovereign MLOps/LLMOps platform with full lifecycle support.
          </p>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-semibold theme-title">Dashboard</h1>
        <p className="theme-subtitle">Tenant overview and active workloads.</p>
      </div>

      {loading ? (
        <div>Loading...</div>
      ) : (
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-5">
          <StatCard title="Datasets" value={stats.datasets} description="Registered assets" />
          <StatCard title="Models" value={stats.models} description="Registry entries" />
          <StatCard title="Deployments" value={stats.deployments} description="Active endpoints" />
          <StatCard title="Experiments" value={stats.experiments} description="Tracked runs" />
          <StatCard title="Training Jobs" value={stats.trainingJobs} description="Queued or running" />
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="theme-accent-card shadow-[0_20px_60px_-40px_rgba(56,189,248,0.8)]">
          <CardHeader>
            <CardTitle className="text-[color:var(--accent-card-text)]">Quick Actions</CardTitle>
            <CardDescription className="text-[color:var(--accent-card-text)] opacity-80">
              Common tasks to get started.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-2">
            <Link
              href="/datasets"
              className="inline-flex items-center rounded-md bg-white/10 px-4 py-2 text-sm font-medium text-white ring-1 ring-cyan-400/40"
            >
              Create dataset
            </Link>
            <Link
              href="/training"
              className="inline-flex items-center rounded-md border border-white/20 px-4 py-2 text-sm font-medium text-white"
            >
              Start training
            </Link>
            <Link
              href="/models"
              className="inline-flex items-center rounded-md border border-white/20 px-4 py-2 text-sm font-medium text-white"
            >
              Register model
            </Link>
          </CardContent>
        </Card>

        <Card className="lg:col-span-2 theme-gradient-indigo">
          <CardHeader>
            <CardTitle>Environment</CardTitle>
            <CardDescription>Air‑gapped and tenant‑isolated by default.</CardDescription>
          </CardHeader>
          <CardContent className="text-sm theme-subtitle space-y-2">
            <div>Storage: MinIO (S3 compatible)</div>
            <div>Serving: vLLM / TensorRT‑LLM / Generic ML</div>
            <div>Observability: Prometheus + Grafana</div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
