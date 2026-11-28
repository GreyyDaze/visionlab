export interface JobStep {
  index: number;
  type: string;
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
  status: string;
  error: string | null;
  steps: JobStep[];
  assets: Asset[];
}
