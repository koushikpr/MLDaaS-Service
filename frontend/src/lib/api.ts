import axios from 'axios';
import type { Project, Run, RunListResponse, Metric, MetricListResponse } from '@/types';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: `${API_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Projects API
export const projectsApi = {
  getAll: async (): Promise<Project[]> => {
    const response = await api.get<Project[]>('/projects');
    return response.data;
  },
  
  getById: async (id: string): Promise<Project> => {
    const response = await api.get<Project>(`/projects/${id}`);
    return response.data;
  },
  
  create: async (data: { name: string; description?: string }): Promise<Project> => {
    const response = await api.post<Project>('/projects', data);
    return response.data;
  },
  
  update: async (id: string, data: { name?: string; description?: string }): Promise<Project> => {
    const response = await api.patch<Project>(`/projects/${id}`, data);
    return response.data;
  },
  
  delete: async (id: string): Promise<void> => {
    await api.delete(`/projects/${id}`);
  },
};

// Runs API
export const runsApi = {
  getAll: async (params?: {
    project_id?: string;
    status?: string;
    page?: number;
    limit?: number;
  }): Promise<RunListResponse> => {
    const response = await api.get<RunListResponse>('/runs', { params });
    return response.data;
  },
  
  getById: async (id: string): Promise<Run> => {
    const response = await api.get<Run>(`/runs/${id}`);
    return response.data;
  },
  
  create: async (data: {
    run_id: string;
    project_id: string;
    name?: string;
    library?: string;
    config?: Record<string, any>;
    hyperparameters?: Record<string, any>;
    system_info?: Record<string, any>;
  }): Promise<Run> => {
    const response = await api.post<Run>('/runs', data);
    return response.data;
  },
  
  update: async (id: string, data: {
    status?: string;
    completed_at?: string;
    total_logs?: number;
    summary?: Record<string, any>;
  }): Promise<Run> => {
    const response = await api.patch<Run>(`/runs/${id}`, data);
    return response.data;
  },
  
  delete: async (id: string): Promise<void> => {
    await api.delete(`/runs/${id}`);
  },
};

// Metrics API
export const metricsApi = {
  getAll: async (params?: {
    run_id?: string;
    metric_name?: string;
    page?: number;
    limit?: number;
  }): Promise<MetricListResponse> => {
    const response = await api.get<MetricListResponse>('/metrics', { params });
    return response.data;
  },
  
  getById: async (id: string): Promise<Metric> => {
    const response = await api.get<Metric>(`/metrics/${id}`);
    return response.data;
  },
  
  create: async (data: {
    run_id: string;
    step: number;
    metric_name: string;
    metric_value?: number;
    metric_type?: string;
    metadata?: Record<string, any>;
  }): Promise<Metric> => {
    const response = await api.post<Metric>('/metrics', data);
    return response.data;
  },
};

export default api;

