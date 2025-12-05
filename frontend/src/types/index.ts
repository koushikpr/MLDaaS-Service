export interface User {
  id: string;
  email: string;
  username: string;
  is_active: boolean;
  created_at: string;
}

export interface Project {
  id: string;
  name: string;
  description?: string;
  user_id: string;
  created_at: string;
  updated_at: string;
}

export interface Run {
  id: string;
  run_id: string;
  project_id: string;
  name?: string;
  status: string;
  library?: string;
  created_at: string;
  completed_at?: string;
  hyperparameters?: Record<string, any>;
  config?: Record<string, any>;
}

export interface Metric {
  id: string;
  run_id: string;
  step: number;
  timestamp: string;
  metric_name: string;
  metric_value?: number;
  metric_type?: string;
  metadata?: Record<string, any>;
}

export interface RunListResponse {
  runs: Run[];
  total: number;
  page: number;
  limit: number;
}

export interface MetricListResponse {
  metrics: Metric[];
  total: number;
  page: number;
  limit: number;
}

