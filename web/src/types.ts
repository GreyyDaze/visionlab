export interface ModelSpec {
  name: string;
  label: string;
  output: string;
  best_for: string;
  kind: string;
  loader: string;
  steps: number;
  size_gb: number;
  quality: string;
  speed: string;
}

export interface ChainSpec {
  name: string;
  label: string;
  output: string;
  best_for: string;
  description: string;
}

export interface JobStep {
  index: number;
  type: string;
  title?: string;
  description?: string;
  status: string;
  output_path: string | null;
  scores: unknown;
  error?: string | null;
  started_at?: string | null;
  finished_at?: string | null;
}

export interface Asset {
  id: number;
  kind: string;
  size: number;
  mime?: string;
  filename?: string;
  created_at?: string | null;
}

export interface Job {
  id: string;
  goal: string;
  chain: string;
  model: string;
  status: string;
  error: string | null;
  progress?: string | null;
  created_at?: string | null;
  updated_at?: string | null;
  started_at?: string | null;
  finished_at?: string | null;
  steps: JobStep[];
  assets: Asset[];
}
