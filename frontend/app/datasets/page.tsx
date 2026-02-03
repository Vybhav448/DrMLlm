// Datasets page
'use client';

import { useEffect, useState } from 'react';
import { apiClient } from '@/lib/api';
import { SectionHeader } from '@/components/ui/SectionHeader';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card';
import { Input } from '@/components/ui/Input';
import { Select } from '@/components/ui/Select';
import { Button } from '@/components/ui/Button';
import { EmptyState } from '@/components/ui/EmptyState';

export default function DatasetsPage() {
  const [datasets, setDatasets] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [name, setName] = useState('');
  const [format, setFormat] = useState('csv');
  const [selectedDataset, setSelectedDataset] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [versions, setVersions] = useState<any[]>([]);
  const [previewRows, setPreviewRows] = useState<any[]>([]);

  const loadDatasets = async () => {
    setLoading(true);
    try {
      const data = await apiClient.getDatasets();
      setDatasets(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDatasets();
  }, []);

  const handleCreate = async () => {
    if (!name) return;
    await apiClient.createDataset({ name, format });
    setName('');
    await loadDatasets();
  };

  const handleUpload = async () => {
    if (!selectedDataset || !file) return;
    await apiClient.uploadDatasetVersion(selectedDataset, file);
    setFile(null);
    await loadVersions(selectedDataset);
  };

  const loadVersions = async (datasetId: string) => {
    const data = await apiClient.getDatasetVersions(datasetId);
    setVersions(data);
  };

  const loadPreview = async (datasetId: string, versionId: string) => {
    const data = await apiClient.getDatasetPreview(datasetId, versionId, 5);
    setPreviewRows(data.rows || []);
  };

  return (
    <div className="space-y-8">
      <SectionHeader
        title="Datasets"
        description="Create and version datasets for training."
      />

      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="theme-gradient-cyan">
          <CardHeader>
            <CardTitle>Create Dataset</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Input
              placeholder="Dataset name"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
            <Select value={format} onChange={(e) => setFormat(e.target.value)}>
              <option value="csv">CSV</option>
              <option value="json">JSON</option>
              <option value="text">Text</option>
              <option value="parquet">Parquet</option>
            </Select>
            <Button onClick={handleCreate}>Create</Button>
          </CardContent>
        </Card>

        <Card className="theme-gradient-indigo">
          <CardHeader>
            <CardTitle>Upload Version</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Select
              value={selectedDataset}
              onChange={async (e) => {
                setSelectedDataset(e.target.value);
                if (e.target.value) {
                  await loadVersions(e.target.value);
                }
              }}
            >
              <option value="">Select dataset</option>
              {datasets.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.name}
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
          <CardTitle>Dataset Versions</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            {versions.map((v) => (
              <div key={v.id} className="flex items-center justify-between rounded-md border px-4 py-2">
                <div>
                  <div className="font-medium">{v.version}</div>
                  <div className="text-xs theme-muted">{v.size_bytes || 0} bytes</div>
                </div>
                <Button variant="ghost" size="sm" onClick={() => loadPreview(selectedDataset, v.id)}>
                  Preview
                </Button>
              </div>
            ))}
            {versions.length === 0 && (
              <EmptyState title="No versions yet" description="Select a dataset to view versions." />
            )}
          </div>
          {previewRows.length > 0 && (
            <div className="mt-4 rounded-md border border-[color:var(--card-border)] bg-[var(--card-bg)] p-4 text-sm">
              <pre className="whitespace-pre-wrap">{JSON.stringify(previewRows, null, 2)}</pre>
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>All Datasets</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <p>Loading...</p>
          ) : (
            <div className="space-y-2">
              {datasets.map((d) => (
                <div
                  key={d.id}
                  className="flex items-center justify-between rounded-md border px-4 py-2"
                >
                  <div>
                    <div className="font-medium">{d.name}</div>
                    <div className="text-xs theme-muted">{d.format}</div>
                  </div>
                  <div className="text-xs theme-muted">{d.size_bytes || 0} bytes</div>
                </div>
              ))}
              {datasets.length === 0 && (
                <EmptyState title="No datasets yet" description="Create your first dataset above." />
              )}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
