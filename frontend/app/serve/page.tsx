// Serving playground page
'use client';

import { useEffect, useState } from 'react';
import { apiClient } from '@/lib/api';
import { ModelPlayground } from '@/components/ModelPlayground';
import { SectionHeader } from '@/components/ui/SectionHeader';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card';
import { Select } from '@/components/ui/Select';
import { EmptyState } from '@/components/ui/EmptyState';

export default function ServePage() {
  const [deployments, setDeployments] = useState<any[]>([]);
  const [selected, setSelected] = useState<string>('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      try {
        const data = await apiClient.getDeployments();
        setDeployments(data);
        if (data.length && !selected) {
          setSelected(data[0].id);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const current = deployments.find((d) => d.id === selected);

  return (
    <div className="space-y-6">
      <SectionHeader title="Serve" description="Chat with deployed models." />

      <Card className="theme-gradient-cyan">
        <CardHeader>
          <CardTitle>Deployment</CardTitle>
        </CardHeader>
        <CardContent>
          <Select value={selected} onChange={(e) => setSelected(e.target.value)}>
            <option value="">Select deployment</option>
            {deployments.map((d) => (
              <option key={d.id} value={d.id}>
                {d.name} ({d.backend})
              </option>
            ))}
          </Select>
        </CardContent>
      </Card>

      <Card className="h-[520px] overflow-hidden">
        {loading ? (
          <div className="p-6">Loading...</div>
        ) : current ? (
          <ModelPlayground deploymentId={current.id} backend={current.backend} />
        ) : (
          <div className="p-6">
            <EmptyState title="No deployments available" description="Deploy a model to start serving." />
          </div>
        )}
      </Card>
    </div>
  );
}
