type Tenant = {
  id: string;
  name: string;
  slug: string;
  description?: string;
};

type Dataset = {
  id: string;
  name: string;
  format: string;
  size_bytes?: number;
};

type DatasetVersion = {
  id: string;
  version: string;
  size_bytes?: number;
};

type Model = {
  id: string;
  name: string;
  model_type: string;
  framework: string;
};

type ModelVersion = {
  id: string;
  version: string;
  stage?: string;
  checksum?: string;
};

type Deployment = {
  id: string;
  name: string;
  backend: string;
};

type Experiment = {
  id: string;
  name: string;
  description?: string;
};

type ExperimentRun = {
  id: string;
  name?: string;
  run_number: number;
  status: string;
};

type Metric = {
  id: string;
  name: string;
  value: number;
};

type TrainingJob = {
  id: string;
  name: string;
  base_model: string;
  status: string;
};

type TenantData = {
  datasets: Dataset[];
  datasetVersions: Record<string, DatasetVersion[]>;
  models: Model[];
  modelVersions: Record<string, ModelVersion[]>;
  deployments: Deployment[];
  experiments: Experiment[];
  runs: Record<string, ExperimentRun[]>;
  metrics: Record<string, Metric[]>;
  trainingJobs: TrainingJob[];
};

const mockTenants: Tenant[] = [
  {
    id: 'tenant-northwind',
    name: 'Northwind Analytics',
    slug: 'northwind',
    description: 'Retail insights and forecasting',
  },
  {
    id: 'tenant-atlas',
    name: 'Atlas Research',
    slug: 'atlas',
    description: 'Life sciences & genomics',
  },
];

const mockData: Record<string, TenantData> = {
  'tenant-northwind': {
    datasets: [
      { id: 'ds-nw-1', name: 'Sales Transactions', format: 'csv', size_bytes: 1245876 },
      { id: 'ds-nw-2', name: 'Customer Profiles', format: 'json', size_bytes: 845120 },
    ],
    datasetVersions: {
      'ds-nw-1': [
        { id: 'dsv-nw-1', version: 'v1', size_bytes: 1245876 },
        { id: 'dsv-nw-2', version: 'v2', size_bytes: 1398452 },
      ],
      'ds-nw-2': [{ id: 'dsv-nw-3', version: 'v1', size_bytes: 845120 }],
    },
    models: [
      { id: 'mdl-nw-1', name: 'Demand Forecaster', model_type: 'regression', framework: 'sklearn' },
      { id: 'mdl-nw-2', name: 'Support Copilot', model_type: 'llm', framework: 'transformers' },
    ],
    modelVersions: {
      'mdl-nw-1': [{ id: 'mdlv-nw-1', version: 'v3', stage: 'production', checksum: 'ok' }],
      'mdl-nw-2': [{ id: 'mdlv-nw-2', version: 'v1', stage: 'staging', checksum: 'ok' }],
    },
    deployments: [
      { id: 'dep-nw-1', name: 'Demand API', backend: 'generic_ml' },
      { id: 'dep-nw-2', name: 'Support Chat', backend: 'vllm' },
    ],
    experiments: [
      { id: 'exp-nw-1', name: 'Forecasting Grid', description: 'Feature + model sweep' },
    ],
    runs: {
      'exp-nw-1': [
        { id: 'run-nw-1', name: 'Baseline', run_number: 1, status: 'completed' },
        { id: 'run-nw-2', name: 'Lag features', run_number: 2, status: 'completed' },
      ],
    },
    metrics: {
      'run-nw-1': [
        { id: 'm-nw-1', name: 'rmse', value: 0.62 },
        { id: 'm-nw-2', name: 'mae', value: 0.44 },
      ],
      'run-nw-2': [
        { id: 'm-nw-3', name: 'rmse', value: 0.49 },
        { id: 'm-nw-4', name: 'mae', value: 0.33 },
      ],
    },
    trainingJobs: [
      { id: 'job-nw-1', name: 'Demand v3 retrain', base_model: 'xgboost', status: 'running' },
    ],
  },
  'tenant-atlas': {
    datasets: [
      { id: 'ds-at-1', name: 'RNA Sequences', format: 'parquet', size_bytes: 2045876 },
      { id: 'ds-at-2', name: 'Clinical Notes', format: 'text', size_bytes: 546920 },
    ],
    datasetVersions: {
      'ds-at-1': [{ id: 'dsv-at-1', version: 'v1', size_bytes: 2045876 }],
      'ds-at-2': [{ id: 'dsv-at-2', version: 'v1', size_bytes: 546920 }],
    },
    models: [
      { id: 'mdl-at-1', name: 'Variant Classifier', model_type: 'classification', framework: 'pytorch' },
      { id: 'mdl-at-2', name: 'Research Assistant', model_type: 'llm', framework: 'transformers' },
    ],
    modelVersions: {
      'mdl-at-1': [{ id: 'mdlv-at-1', version: 'v2', stage: 'production', checksum: 'ok' }],
      'mdl-at-2': [{ id: 'mdlv-at-2', version: 'v1', stage: 'development', checksum: 'ok' }],
    },
    deployments: [
      { id: 'dep-at-1', name: 'Variant API', backend: 'generic_ml' },
      { id: 'dep-at-2', name: 'Research Chat', backend: 'tensorrt_llm' },
    ],
    experiments: [
      { id: 'exp-at-1', name: 'LoRA Fine-tune', description: 'Adapter sweep' },
    ],
    runs: {
      'exp-at-1': [
        { id: 'run-at-1', name: 'LoRA-4', run_number: 1, status: 'completed' },
        { id: 'run-at-2', name: 'LoRA-8', run_number: 2, status: 'completed' },
      ],
    },
    metrics: {
      'run-at-1': [
        { id: 'm-at-1', name: 'accuracy', value: 0.91 },
        { id: 'm-at-2', name: 'f1', value: 0.88 },
      ],
      'run-at-2': [
        { id: 'm-at-3', name: 'accuracy', value: 0.93 },
        { id: 'm-at-4', name: 'f1', value: 0.9 },
      ],
    },
    trainingJobs: [
      { id: 'job-at-1', name: 'Assistant fine-tune', base_model: 'mistral-7b', status: 'queued' },
    ],
  },
};

const createId = (prefix: string) => {
  if (typeof crypto !== 'undefined' && 'randomUUID' in crypto) {
    return `${prefix}-${crypto.randomUUID()}`;
  }
  return `${prefix}-${Math.random().toString(36).slice(2, 9)}`;
};

const resolveTenant = (tenantId?: string | null) => {
  if (tenantId && mockData[tenantId]) return tenantId;
  return mockTenants[0].id;
};

export const mockApi = {
  getTenants: () => [...mockTenants],
  createTenant: (data: { name: string; slug: string; description?: string }) => {
    const tenant = { id: createId('tenant'), ...data };
    mockTenants.push(tenant);
    mockData[tenant.id] = {
      datasets: [],
      datasetVersions: {},
      models: [],
      modelVersions: {},
      deployments: [],
      experiments: [],
      runs: {},
      metrics: {},
      trainingJobs: [],
    };
    return tenant;
  },
  getDatasets: (tenantId?: string | null) => {
    const id = resolveTenant(tenantId);
    return mockData[id].datasets;
  },
  createDataset: (tenantId: string | null, data: { name: string; format: string }) => {
    const id = resolveTenant(tenantId);
    const dataset = { id: createId('ds'), name: data.name, format: data.format };
    mockData[id].datasets.push(dataset);
    mockData[id].datasetVersions[dataset.id] = [];
    return dataset;
  },
  getDatasetVersions: (tenantId: string | null, datasetId: string) => {
    const id = resolveTenant(tenantId);
    return mockData[id].datasetVersions[datasetId] || [];
  },
  uploadDatasetVersion: (tenantId: string | null, datasetId: string, version: string) => {
    const id = resolveTenant(tenantId);
    const newVersion = { id: createId('dsv'), version };
    if (!mockData[id].datasetVersions[datasetId]) {
      mockData[id].datasetVersions[datasetId] = [];
    }
    mockData[id].datasetVersions[datasetId].push(newVersion);
    return newVersion;
  },
  getModels: (tenantId?: string | null) => {
    const id = resolveTenant(tenantId);
    return mockData[id].models;
  },
  createModel: (tenantId: string | null, data: { name: string; model_type: string; framework: string }) => {
    const id = resolveTenant(tenantId);
    const model = {
      id: createId('mdl'),
      name: data.name,
      model_type: data.model_type,
      framework: data.framework,
    };
    mockData[id].models.push(model);
    mockData[id].modelVersions[model.id] = [];
    return model;
  },
  getModelVersions: (tenantId: string | null, modelId: string) => {
    const id = resolveTenant(tenantId);
    return mockData[id].modelVersions[modelId] || [];
  },
  uploadModelVersion: (tenantId: string | null, modelId: string, version: string) => {
    const id = resolveTenant(tenantId);
    const newVersion = {
      id: createId('mdlv'),
      version,
      stage: 'development',
      checksum: 'ok',
    };
    if (!mockData[id].modelVersions[modelId]) {
      mockData[id].modelVersions[modelId] = [];
    }
    mockData[id].modelVersions[modelId].push(newVersion);
    return newVersion;
  },
  getDeployments: (tenantId?: string | null) => {
    const id = resolveTenant(tenantId);
    return mockData[id].deployments;
  },
  getExperiments: (tenantId?: string | null) => {
    const id = resolveTenant(tenantId);
    return mockData[id].experiments;
  },
  getExperimentRuns: (tenantId: string | null, experimentId: string) => {
    const id = resolveTenant(tenantId);
    return mockData[id].runs[experimentId] || [];
  },
  getRunMetrics: (tenantId: string | null, runId: string) => {
    const id = resolveTenant(tenantId);
    return mockData[id].metrics[runId] || [];
  },
  getTrainingJobs: (tenantId?: string | null) => {
    const id = resolveTenant(tenantId);
    return mockData[id].trainingJobs;
  },
  createTrainingJob: (tenantId: string | null, data: { name: string; base_model: string }) => {
    const id = resolveTenant(tenantId);
    const job = { id: createId('job'), name: data.name, base_model: data.base_model, status: 'queued' };
    mockData[id].trainingJobs.push(job);
    return job;
  },
  createDeployment: (tenantId: string | null, data: { name: string; backend: string }) => {
    const id = resolveTenant(tenantId);
    const deployment = { id: createId('dep'), name: data.name, backend: data.backend };
    mockData[id].deployments.push(deployment);
    return deployment;
  },
  startTrainingJob: (tenantId: string | null, jobId: string) => {
    const id = resolveTenant(tenantId);
    const job = mockData[id].trainingJobs.find((item) => item.id === jobId);
    if (job) job.status = 'running';
    return job;
  },
};
