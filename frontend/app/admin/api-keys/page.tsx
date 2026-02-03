// API Keys admin page
'use client';

import { useEffect, useState } from 'react';
import { apiClient } from '@/lib/api';
import { SectionHeader } from '@/components/ui/SectionHeader';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card';
import { Input } from '@/components/ui/Input';
import { Select } from '@/components/ui/Select';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { EmptyState } from '@/components/ui/EmptyState';

export default function ApiKeysPage() {
  const [keys, setKeys] = useState<any[]>([]);
  const [name, setName] = useState('');
  const [createdKey, setCreatedKey] = useState<string | null>(null);
  const [providerKeys, setProviderKeys] = useState<any[]>([]);
  const [providerName, setProviderName] = useState('');
  const [providerKey, setProviderKey] = useState('');
  const [provider, setProvider] = useState('openai');
  const [providerSaved, setProviderSaved] = useState(false);

  const load = async () => {
    const [apiKeys, providerKeysData] = await Promise.all([
      apiClient.getApiKeys(),
      apiClient.getProviderKeys(),
    ]);
    setKeys(apiKeys);
    setProviderKeys(providerKeysData);
  };

  useEffect(() => {
    load();
  }, []);

  const handleCreate = async () => {
    if (!name) return;
    const resp = await apiClient.createApiKey(name);
    setCreatedKey(resp.api_key);
    setName('');
    await load();
  };

  const handleCreateProviderKey = async () => {
    if (!providerName || !providerKey) return;
    await apiClient.createProviderKey({
      provider,
      name: providerName,
      api_key: providerKey,
    });
    setProviderName('');
    setProviderKey('');
    setProviderSaved(true);
    await load();
  };

  return (
    <div className="space-y-8">
      <SectionHeader title="API Keys" description="Create service account keys." />

      <Card>
        <CardHeader>
          <CardTitle>Create API Key</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <div className="flex flex-col gap-3 md:flex-row">
            <Input
              className="flex-1"
              placeholder="Key name"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
            <Button onClick={handleCreate}>Create</Button>
          </div>
          {createdKey && (
            <div className="rounded-md border border-emerald-200 bg-emerald-50 p-3 text-sm">
              <div className="font-medium text-emerald-800">New API key</div>
              <div className="text-emerald-700 break-all">{createdKey}</div>
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Provider Keys</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <div className="text-sm theme-subtitle">
            Store provider keys (OpenAI, Anthropic, etc.) for LLM training/serving. Keys are encrypted at rest.
          </div>
          <div className="grid gap-3 md:grid-cols-[200px_1fr]">
            <Select value={provider} onChange={(e) => setProvider(e.target.value)}>
              <option value="openai">OpenAI</option>
              <option value="anthropic">Anthropic</option>
              <option value="azure-openai">Azure OpenAI</option>
              <option value="cohere">Cohere</option>
              <option value="huggingface">Hugging Face</option>
              <option value="mistral">Mistral</option>
            </Select>
            <Input
              placeholder="Key name"
              value={providerName}
              onChange={(e) => setProviderName(e.target.value)}
            />
          </div>
          <Input
            placeholder="Provider API key (stored encrypted)"
            value={providerKey}
            onChange={(e) => setProviderKey(e.target.value)}
            type="password"
          />
          <Button onClick={handleCreateProviderKey}>Save provider key</Button>
          {providerSaved && (
            <div className="rounded-md border border-emerald-200 bg-emerald-50 p-3 text-sm">
              <div className="font-medium text-emerald-800">Provider key saved</div>
              <div className="text-emerald-700">The key is encrypted at rest.</div>
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Existing Keys</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            {keys.map((k) => (
              <div key={k.id} className="flex items-center justify-between rounded-md border px-4 py-2">
                <div>
                  <div className="font-medium">{k.name}</div>
                  <div className="text-xs theme-muted">Prefix: {k.key_prefix}</div>
                </div>
                <Badge>Active</Badge>
              </div>
            ))}
            {keys.length === 0 && (
              <EmptyState title="No API keys yet" description="Create a key to authenticate services." />
            )}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Provider Key Inventory</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            {providerKeys.map((k) => (
              <div key={k.id} className="flex items-center justify-between rounded-md border px-4 py-2">
                <div>
                  <div className="font-medium">{k.name}</div>
                  <div className="text-xs theme-muted">
                    Provider: {k.provider} · Prefix: {k.key_prefix}
                  </div>
                </div>
                <Badge>Active</Badge>
              </div>
            ))}
            {providerKeys.length === 0 && (
              <EmptyState title="No provider keys yet" description="Save keys to unlock LLM training and serving." />
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
