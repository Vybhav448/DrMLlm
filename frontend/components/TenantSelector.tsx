// Tenant selector component
'use client';

import { useState, useEffect } from 'react';
import { useAppStore } from '@/lib/store';
import { apiClient } from '@/lib/api';
import { Select } from '@/components/ui/Select';

export function TenantSelector() {
  const { currentTenant, tenants, setCurrentTenant, setTenants } = useAppStore();
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadTenants();
  }, []);

  useEffect(() => {
    if (currentTenant) {
      apiClient.setTenantId(currentTenant.id);
    }
  }, [currentTenant]);


  const selectSeedTenant = (loadedTenants: typeof tenants) => {
    if (currentTenant || loadedTenants.length === 0) return;
    const seedTenant =
      loadedTenants.find((tenant) => tenant.slug?.toLowerCase() === 'demo') ||
      loadedTenants.find((tenant) => tenant.name?.toLowerCase().includes('demo')) ||
      loadedTenants[0];
    if (seedTenant) {
      setCurrentTenant(seedTenant);
      apiClient.setTenantId(seedTenant.id);
    }
  };

  const loadTenants = async () => {
    try {
      setLoading(true);
      const data = await apiClient.getTenants();
      setTenants(data);
      selectSeedTenant(data);
    } catch (error) {
      console.error('Failed to load tenants:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleTenantChange = (tenantId: string) => {
    const tenant = tenants.find((t) => t.id === tenantId);
    if (tenant) {
      setCurrentTenant(tenant);
      apiClient.setTenantId(tenant.id);
    }
  };

  if (loading) {
    return <div>Loading tenants...</div>;
  }

  return (
    <div className="flex items-center gap-2 text-sm">
      <span className="text-[color:var(--nav-text)]">Tenant</span>
      <Select
        id="tenant-select"
        value={currentTenant?.id || ''}
        onChange={(e) => handleTenantChange(e.target.value)}
        className="tenant-select min-w-[180px] border-[color:var(--toggle-border)] bg-[var(--toggle-bg)] text-[color:var(--nav-text)]"
      >
        <option value="">Select tenant</option>
        {tenants.map((tenant) => (
          <option key={tenant.id} value={tenant.id}>
            {tenant.name}
          </option>
        ))}
      </Select>
    </div>
  );
}
