// Admin landing page
'use client';

import Link from 'next/link';
import { SectionHeader } from '@/components/ui/SectionHeader';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card';

export default function AdminPage() {
  return (
    <div className="space-y-8">
      <SectionHeader title="Admin" description="Tenant and access management." />

      <div className="grid gap-6 md:grid-cols-2">
        <Link href="/admin/tenants">
          <Card className="h-full transition hover:border-slate-300">
            <CardHeader>
              <CardTitle>Tenants</CardTitle>
            </CardHeader>
            <CardContent className="text-sm theme-subtitle">
              Create and manage tenant namespaces.
            </CardContent>
          </Card>
        </Link>
        <Link href="/admin/api-keys">
          <Card className="h-full transition hover:border-slate-300">
            <CardHeader>
              <CardTitle>API Keys</CardTitle>
            </CardHeader>
            <CardContent className="text-sm theme-subtitle">
              Issue service account keys for serving.
            </CardContent>
          </Card>
        </Link>
      </div>
    </div>
  );
}
