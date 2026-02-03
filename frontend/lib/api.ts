// API client for backend
import axios, { AxiosInstance } from 'axios';
import { mockApi } from './mockData';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

class APIClient {
  private client: AxiosInstance;
  private tenantId: string | null = null;
  private useMocks = process.env.NEXT_PUBLIC_USE_MOCKS === 'true';

  constructor() {
    this.client = axios.create({
      baseURL: `${API_URL}/api/v1`,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add request interceptor for tenant context
    this.client.interceptors.request.use((config) => {
      if (this.tenantId) {
        config.headers['X-Tenant-ID'] = this.tenantId;
      }
      // Add auth token if available
      const token = localStorage.getItem('auth_token');
      if (token) {
        config.headers['Authorization'] = `Bearer ${token}`;
      }
      return config;
    });
  }

  setTenantId(tenantId: string) {
    this.tenantId = tenantId;
  }

  clearTenantId() {
    this.tenantId = null;
  }

  setAuthToken(token: string) {
    localStorage.setItem('auth_token', token);
  }

  clearAuthToken() {
    localStorage.removeItem('auth_token');
  }

  private shouldFallback(error: unknown) {
    if (this.useMocks) return true;
    if (axios.isAxiosError(error)) {
      return !error.response;
    }
    return false;
  }

  private async withFallback<T>(
    request: () => Promise<T>,
    fallback: () => T | Promise<T>
  ): Promise<T> {
    if (this.useMocks) {
      return await fallback();
    }
    try {
      return await request();
    } catch (error) {
      if (this.shouldFallback(error)) {
        return await fallback();
      }
      throw error;
    }
  }

  // Tenant endpoints
  async getTenants() {
    return this.withFallback(
      async () => {
        const response = await this.client.get('/tenants/');
        return response.data;
      },
      () => mockApi.getTenants()
    );
  }

  async getTenant(tenantId: string) {
    return this.withFallback(
      async () => {
        const response = await this.client.get(`/tenants/${tenantId}`);
        return response.data;
      },
      () => mockApi.getTenants().find((tenant) => tenant.id === tenantId)
    );
  }

  // Dataset endpoints
  async getDatasets(projectId?: string) {
    const params = projectId ? { project_id: projectId } : {};
    return this.withFallback(
      async () => {
        const response = await this.client.get('/datasets/', { params });
        return response.data;
      },
      () => mockApi.getDatasets(this.tenantId)
    );
  }

  async getDataset(datasetId: string) {
    return this.withFallback(
      async () => {
        const response = await this.client.get(`/datasets/${datasetId}`);
        return response.data;
      },
      () => mockApi.getDatasets(this.tenantId).find((dataset) => dataset.id === datasetId)
    );
  }

  async createDataset(data: {
    name: string;
    project_id?: string;
    description?: string;
    format: string;
  }) {
    return this.withFallback(
      async () => {
        const response = await this.client.post('/datasets/', data);
        return response.data;
      },
      () => mockApi.createDataset(this.tenantId, { name: data.name, format: data.format })
    );
  }

  async uploadDatasetVersion(
    datasetId: string,
    file: File,
    version: string = 'latest'
  ) {
    const formData = new FormData();
    formData.append('file', file);
    return this.withFallback(
      async () => {
        const response = await this.client.post(
          `/datasets/${datasetId}/versions?version=${version}`,
          formData,
          {
            headers: {
              'Content-Type': 'multipart/form-data',
            },
          }
        );
        return response.data;
      },
      () => mockApi.uploadDatasetVersion(this.tenantId, datasetId, version)
    );
  }

  async getDatasetSchema(datasetId: string) {
    return this.withFallback(
      async () => {
        const response = await this.client.get(`/datasets/${datasetId}/schema`);
        return response.data;
      },
      () => ({ columns: [], inferred: true })
    );
  }

  async getDatasetVersions(datasetId: string) {
    return this.withFallback(
      async () => {
        const response = await this.client.get(`/datasets/${datasetId}/versions`);
        return response.data;
      },
      () => mockApi.getDatasetVersions(this.tenantId, datasetId)
    );
  }

  async getDatasetPreview(datasetId: string, versionId: string, limit: number = 10) {
    return this.withFallback(
      async () => {
        const response = await this.client.get(
          `/datasets/${datasetId}/versions/${versionId}/preview`,
          { params: { limit } }
        );
        return response.data;
      },
      () => ({ rows: [], limit })
    );
  }

  // Model endpoints
  async getModels(projectId?: string, modelType?: string) {
    const params: any = {};
    if (projectId) params.project_id = projectId;
    if (modelType) params.model_type = modelType;
    return this.withFallback(
      async () => {
        const response = await this.client.get('/models/', { params });
        return response.data;
      },
      () => mockApi.getModels(this.tenantId)
    );
  }

  async getModelVersions(modelId: string) {
    return this.withFallback(
      async () => {
        const response = await this.client.get(`/models/${modelId}/versions`);
        return response.data;
      },
      () => mockApi.getModelVersions(this.tenantId, modelId)
    );
  }

  async getModel(modelId: string) {
    return this.withFallback(
      async () => {
        const response = await this.client.get(`/models/${modelId}`);
        return response.data;
      },
      () => mockApi.getModels(this.tenantId).find((model) => model.id === modelId)
    );
  }

  async createModel(data: {
    name: string;
    model_type: string;
    framework: string;
    project_id?: string;
    description?: string;
  }) {
    return this.withFallback(
      async () => {
        const response = await this.client.post('/models/', data);
        return response.data;
      },
      () =>
        mockApi.createModel(this.tenantId, {
          name: data.name,
          model_type: data.model_type,
          framework: data.framework,
        })
    );
  }

  async uploadModelVersion(
    modelId: string,
    file: File,
    version: string = 'latest',
    stage: string = 'development'
  ) {
    const formData = new FormData();
    formData.append('file', file);
    return this.withFallback(
      async () => {
        const response = await this.client.post(
          `/models/${modelId}/versions?version=${version}&stage=${stage}`,
          formData,
          {
            headers: {
              'Content-Type': 'multipart/form-data',
            },
          }
        );
        return response.data;
      },
      () => mockApi.uploadModelVersion(this.tenantId, modelId, version)
    );
  }

  async deployModel(
    modelId: string,
    versionId: string,
    data: {
      name: string;
      backend: string;
      replicas?: number;
      gpu_count?: number;
      cpu_cores?: number;
      memory_gb?: number;
    }
  ) {
    return this.withFallback(
      async () => {
        const response = await this.client.post(
          `/models/${modelId}/versions/${versionId}/deploy`,
          data
        );
        return response.data;
      },
      () => mockApi.createDeployment(this.tenantId, { name: data.name, backend: data.backend })
    );
  }

  async getDeployments(modelId?: string) {
    const params = modelId ? { model_id: modelId } : {};
    return this.withFallback(
      async () => {
        const response = await this.client.get('/models/deployments/', { params });
        return response.data;
      },
      () => mockApi.getDeployments(this.tenantId)
    );
  }

  // Experiments
  async getExperiments() {
    return this.withFallback(
      async () => {
        const response = await this.client.get('/experiments/');
        return response.data;
      },
      () => mockApi.getExperiments(this.tenantId)
    );
  }

  async getExperimentRuns(experimentId: string) {
    return this.withFallback(
      async () => {
        const response = await this.client.get(`/experiments/${experimentId}/runs`);
        return response.data;
      },
      () => mockApi.getExperimentRuns(this.tenantId, experimentId)
    );
  }

  async getRunMetrics(runId: string) {
    return this.withFallback(
      async () => {
        const response = await this.client.get(`/experiments/runs/${runId}/metrics`);
        return response.data;
      },
      () => mockApi.getRunMetrics(this.tenantId, runId)
    );
  }

  // Admin
  async createTenant(data: {
    name: string;
    slug: string;
    description?: string;
  }) {
    return this.withFallback(
      async () => {
        const response = await this.client.post('/tenants/', data);
        return response.data;
      },
      () => mockApi.createTenant(data)
    );
  }

  async getApiKeys() {
    return this.withFallback(
      async () => {
        const response = await this.client.get('/auth/api-keys');
        return response.data;
      },
      () => []
    );
  }

  async createApiKey(name: string) {
    return this.withFallback(
      async () => {
        const response = await this.client.post('/auth/api-keys', { name });
        return response.data;
      },
      () => ({ api_key: 'mock-key', name })
    );
  }

  async getProviderKeys() {
    return this.withFallback(
      async () => {
        const response = await this.client.get('/auth/provider-keys');
        return response.data;
      },
      () => []
    );
  }

  async createProviderKey(data: { provider: string; name: string; api_key: string }) {
    return this.withFallback(
      async () => {
        const response = await this.client.post('/auth/provider-keys', data);
        return response.data;
      },
      () => ({
        id: 'mock-provider-key',
        provider: data.provider,
        name: data.name,
        key_prefix: data.api_key.slice(0, 8),
        is_active: true,
      })
    );
  }

  // Training endpoints
  async getTrainingJobs() {
    return this.withFallback(
      async () => {
        const response = await this.client.get('/training/jobs');
        return response.data;
      },
      () => mockApi.getTrainingJobs(this.tenantId)
    );
  }

  async createTrainingJob(data: {
    name: string;
    dataset_version_id: string;
    base_model: string;
    hyperparameters?: Record<string, any>;
    config?: Record<string, any>;
  }) {
    return this.withFallback(
      async () => {
        const response = await this.client.post('/training/jobs', data);
        return response.data;
      },
      () => mockApi.createTrainingJob(this.tenantId, { name: data.name, base_model: data.base_model })
    );
  }

  async startTrainingJob(jobId: string) {
    return this.withFallback(
      async () => {
        const response = await this.client.post(`/training/jobs/${jobId}/start`);
        return response.data;
      },
      () => mockApi.startTrainingJob(this.tenantId, jobId)
    );
  }

  // Prediction endpoints
  async predict(
    deploymentId: string,
    backend: string,
    data: any
  ) {
    // This would call the appropriate backend endpoint
    // For now, a generic prediction endpoint
    const response = await this.client.post(
      `/predict/${deploymentId}`,
      { backend, ...data }
    );
    return response.data;
  }

  async chatCompletion(deploymentId: string, payload: any) {
    const response = await this.client.post(`/serve/${deploymentId}/chat/completions`, payload);
    return response.data;
  }

  async completion(deploymentId: string, payload: any) {
    const response = await this.client.post(`/serve/${deploymentId}/completions`, payload);
    return response.data;
  }
}

export const apiClient = new APIClient();
