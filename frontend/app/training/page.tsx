// Training page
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

export default function TrainingPage() {
  const [jobs, setJobs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [name, setName] = useState('');
  const [datasetVersionId, setDatasetVersionId] = useState('');
  const [baseModel, setBaseModel] = useState('mistral-7b');
  const [trainer, setTrainer] = useState('stub');
  const [loraMode, setLoraMode] = useState('none');
  const [batchSize, setBatchSize] = useState('');
  const [epochs, setEpochs] = useState('');

  const loadJobs = async () => {
    setLoading(true);
    try {
      const data = await apiClient.getTrainingJobs();
      setJobs(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadJobs();
  }, []);

  const handleCreate = async () => {
    if (!name || !datasetVersionId || !baseModel) return;
    await apiClient.createTrainingJob({
      name,
      dataset_version_id: datasetVersionId,
      base_model: baseModel,
      config: {
        trainer,
        lora: loraMode === 'none' ? undefined : { mode: loraMode },
      },
      hyperparameters: {
        batch_size: batchSize ? Number(batchSize) : 1,
        num_train_epochs: epochs ? Number(epochs) : 1,
      },
    });
    setName('');
    await loadJobs();
  };

  const handleStart = async (jobId: string) => {
    await apiClient.startTrainingJob(jobId);
    await loadJobs();
  };

  return (
    <div className="space-y-8">
      <SectionHeader title="Training" description="Launch LLM fine-tuning jobs." />

      <Card>
        <CardHeader>
          <CardTitle>Create Training Job</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-3 md:grid-cols-3">
            <Input
              placeholder="Job name"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
            <Input
              placeholder="Dataset version ID"
              value={datasetVersionId}
              onChange={(e) => setDatasetVersionId(e.target.value)}
            />
            <Input
              placeholder="Base model (HF name or local path)"
              value={baseModel}
              onChange={(e) => setBaseModel(e.target.value)}
            />
          </div>
          <div className="grid gap-3 md:grid-cols-4">
            <Select value={trainer} onChange={(e) => setTrainer(e.target.value)}>
              <option value="stub">Stub trainer</option>
              <option value="hf">Hugging Face Trainer</option>
            </Select>
            <Select value={loraMode} onChange={(e) => setLoraMode(e.target.value)}>
              <option value="none">No LoRA</option>
              <option value="lora">LoRA</option>
              <option value="qlora">QLoRA</option>
            </Select>
            <Input
              type="number"
              min={1}
              placeholder="Batch size (default 1)"
              value={batchSize}
              onChange={(e) => setBatchSize(e.target.value)}
            />
            <Input
              type="number"
              min={1}
              placeholder="Epochs (default 1)"
              value={epochs}
              onChange={(e) => setEpochs(e.target.value)}
            />
          </div>
          <Button onClick={handleCreate}>Create Job</Button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Training Jobs</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <p>Loading...</p>
          ) : (
            <div className="space-y-2">
              {jobs.map((job) => (
                <div
                  key={job.id}
                  className="flex flex-wrap items-center justify-between gap-3 rounded-md border px-4 py-2"
                >
                  <div>
                    <div className="font-medium">{job.name}</div>
                    <div className="text-xs theme-muted">{job.base_model}</div>
                  </div>
                  <div className="flex items-center gap-3">
                    <Badge tone={job.status === 'completed' ? 'success' : 'default'}>
                      {job.status}
                    </Badge>
                    <Button variant="secondary" size="sm" onClick={() => handleStart(job.id)}>
                      Start
                    </Button>
                  </div>
                </div>
              ))}
              {jobs.length === 0 && (
                <EmptyState title="No jobs yet" description="Create a job to begin training." />
              )}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
