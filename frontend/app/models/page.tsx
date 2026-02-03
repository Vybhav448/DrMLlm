// Models page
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

export default function ModelsPage() {
  const [models, setModels] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [name, setName] = useState('');
  const [modelType, setModelType] = useState('llm');
  const [framework, setFramework] = useState('transformers');
  const [selectedModel, setSelectedModel] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [versions, setVersions] = useState<any[]>([]);
  const [selectedVersion, setSelectedVersion] = useState('');
  const [deployName, setDeployName] = useState('');
  const [backend, setBackend] = useState('generic_ml');

  const loadModels = async () => {
    setLoading(true);
    try {
      const data = await apiClient.getModels();
      setModels(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadModels();
  }, []);

  const handleCreate = async () => {
    if (!name) return;
    await apiClient.createModel({
      name,
      model_type: modelType,
      framework,
    });
    setName('');
    await loadModels();
  };

  const handleUpload = async () => {
    if (!selectedModel || !file) return;
    await apiClient.uploadModelVersion(selectedModel, file);
    setFile(null);
    await loadVersions(selectedModel);
  };

  const loadVersions = async (modelId: string) => {
    const data = await apiClient.getModelVersions(modelId);
    setVersions(data);
    if (data.length && !selectedVersion) {
      setSelectedVersion(data[0].id);
    }
  };

  return (
    <div className="space-y-8">
      <SectionHeader title="Models" description="Register and deploy LLMs and ML models." />

      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="theme-gradient-cyan">
          <CardHeader>
            <CardTitle>Create Model</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Input
              placeholder="Model name"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
            <Select value={modelType} onChange={(e) => setModelType(e.target.value)}>
              <option value="llm">LLM</option>
              <option value="classification">Classification</option>
              <option value="regression">Regression</option>
              <option value="multimodal">Multimodal</option>
            </Select>
            <Select value={framework} onChange={(e) => setFramework(e.target.value)}>
              <option value="transformers">Transformers</option>
              <option value="pytorch">PyTorch</option>
              <option value="tensorflow">TensorFlow</option>
              <option value="sklearn">scikit-learn</option>
            </Select>
            <Button onClick={handleCreate}>Create</Button>
          </CardContent>
        </Card>

        <Card className="theme-gradient-indigo">
          <CardHeader>
            <CardTitle>Upload Model Version</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Select
              value={selectedModel}
              onChange={async (e) => {
                setSelectedModel(e.target.value);
                if (e.target.value) {
                  await loadVersions(e.target.value);
                }
              }}
            >
              <option value="">Select model</option>
              {models.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name}
                </option>
              ))}
            </Select>
            <Input type="file" onChange={(e) => setFile(e.target.files?.[0] || null)} />
            <Button onClick={handleUpload}>Upload</Button>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Deploy Model</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-3 md:grid-cols-4">
            <Input
              placeholder="Deployment name"
              value={deployName}
              onChange={(e) => setDeployName(e.target.value)}
            />
            <Select
              value={selectedModel}
              onChange={async (e) => {
                setSelectedModel(e.target.value);
                if (e.target.value) {
                  await loadVersions(e.target.value);
                }
              }}
            >
              <option value="">Select model</option>
              {models.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name}
                </option>
              ))}
            </Select>
            <Select value={selectedVersion} onChange={(e) => setSelectedVersion(e.target.value)}>
              <option value="">Select version</option>
              {versions.map((v) => (
                <option key={v.id} value={v.id}>
                  {v.version}
                </option>
              ))}
            </Select>
            <Select value={backend} onChange={(e) => setBackend(e.target.value)}>
              <option value="generic_ml">Generic ML</option>
              <option value="vllm">vLLM</option>
              <option value="tensorrt_llm">TensorRT-LLM</option>
            </Select>
          </div>
          <Button
            onClick={async () => {
              if (!selectedModel || !selectedVersion || !deployName) return;
              await apiClient.deployModel(selectedModel, selectedVersion, {
                name: deployName,
                backend,
              });
              setDeployName('');
            }}
          >
            Deploy
          </Button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Model Versions</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            {versions.map((v) => (
              <div key={v.id} className="flex items-center justify-between rounded-md border px-4 py-2">
                <div>
                  <div className="font-medium">{v.version}</div>
                  <div className="text-xs theme-muted">{v.stage || 'development'}</div>
                </div>
                <Badge>{v.checksum ? 'Tracked' : 'Pending'}</Badge>
              </div>
            ))}
            {versions.length === 0 && (
              <EmptyState title="No versions yet" description="Select a model to view versions." />
            )}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Model Catalog</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <p>Loading...</p>
          ) : (
            <div className="space-y-2">
              {models.map((m) => (
                <div
                  key={m.id}
                  className="flex flex-wrap items-center justify-between gap-3 rounded-md border px-4 py-2"
                >
                  <div>
                    <div className="font-medium">{m.name}</div>
                    <div className="text-xs theme-muted">{m.model_type}</div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge>{m.framework}</Badge>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={async () => {
                        await loadVersions(m.id);
                        setSelectedModel(m.id);
                      }}
                    >
                      Versions
                    </Button>
                  </div>
                </div>
              ))}
              {models.length === 0 && (
                <EmptyState title="No models yet" description="Create a model to populate the registry." />
              )}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
