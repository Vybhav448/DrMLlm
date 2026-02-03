// Tenants admin page
'use client';

import { useEffect, useState } from 'react';
import { apiClient } from '@/lib/api';
import { SectionHeader } from '@/components/ui/SectionHeader';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card';
import { Input } from '@/components/ui/Input';
import { Button } from '@/components/ui/Button';
import { EmptyState } from '@/components/ui/EmptyState';

export default function TenantsAdminPage() {
  const [tenants, setTenants] = useState<any[]>([]);
  const [name, setName] = useState('');
  const [slug, setSlug] = useState('');
  const [description, setDescription] = useState('');

  const load = async () => {
    const data = await apiClient.getTenants();
    setTenants(data);
  };

  useEffect(() => {
    load();
  }, []);

  const handleCreate = async () => {
    if (!name || !slug) return;
    await apiClient.createTenant({ name, slug, description });
    setName('');
    setSlug('');
    setDescription('');
    await load();
  };

  return (
    <div className="space-y-8">
      <SectionHeader title="Tenants" description="Manage tenants and namespaces." />

      <Card>
        <CardHeader>
          <CardTitle>Create Tenant</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <div className="grid gap-3 md:grid-cols-3">
            <Input
              placeholder="Tenant name"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
            <Input
              placeholder="Tenant slug"
              value={slug}
              onChange={(e) => setSlug(e.target.value)}
            />
            <Input
              placeholder="Description"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
            />
          </div>
          <Button onClick={handleCreate}>Create</Button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>All Tenants</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            {tenants.map((t) => (
              <div key={t.id} className="rounded-md border px-4 py-2">
                <div className="font-medium">{t.name}</div>
                <div className="text-xs theme-muted">{t.slug}</div>
              </div>
            ))}
            {tenants.length === 0 && (
              <EmptyState title="No tenants" description="Create a tenant to start isolating workloads." />
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
