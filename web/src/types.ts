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
}

export interface Asset {
  id: number;
  kind: string;
  size: number;
}

export interface Job {
  id: string;
  goal: string;
  chain: string;
  model: string;
  status: string;
  error: string | null;
  steps: JobStep[];
  assets: Asset[];
}
