# Platform setup (Neon + Supabase Storage)

The dashboard runs locally; Neon stores state and Supabase Storage holds files.

## 1. Neon Postgres

1. Create a Neon project and database.
2. Enable the `vector` extension:
   ```sql
   CREATE EXTENSION IF NOT EXISTS vector;
   ```
3. Copy the connection string (pooled, SSL).

## 2. Supabase Storage

1. Create a bucket named `visionlab` (or set `SUPABASE_BUCKET`).
2. Create a service-role key with storage access.
3. Files are uploaded under `<job_id>/<filename>`.

## 3. Environment variables

```bash
export DATABASE_URL="postgresql://user:pass@host/visionlab?sslmode=require"
export SUPABASE_URL="https://your-project.supabase.co"
export SUPABASE_KEY="your-service-role-key"
export SUPABASE_BUCKET="visionlab"
export DASHBOARD_TOKEN="choose-a-long-random-token"
export VISIONLAB_LOW_MEMORY=1
export VISIONLAB_VLM_CPU=1
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
```

Never commit these values. On Kaggle, store them as notebook Secrets.

## 4. Start the backend

```bash
cd visionlab
python -m visionlab.cli serve --host 0.0.0.0 --port 8000
```

## 5. Start the frontend

```bash
cd visionlab/web
npm install
npm run dev
```

Open `http://localhost:5173` and enter the API token in the top-right field.

## 6. Kaggle API with Cloudflare Tunnel

Use `deploy/notebooks/visionlab.ipynb` (the only notebook). It starts the FastAPI
server on Kaggle and a Cloudflare quick tunnel. The tunnel URL changes each
session; copy it into a local `web/.env.local` as:

```
VITE_API_URL=<tunnel-url>
```

No Cloudflare account or token is needed for a quick tunnel. Keep all database
and storage credentials in Kaggle Secrets, never in the notebook code.

## 6b. Private access with Tailscale

```bash
tailscale serve --https 443 http://localhost:5173
# Only enable funnel if public access is required:
tailscale funnel 443 on
```

## 7. RAG memory

Semantic embeddings use `sentence-transformers/all-MiniLM-L6-v2` (384 dims).
Override with `VISIONLAB_EMBEDDING_MODEL`. Set `VISIONLAB_EMBEDDINGS=hash` only
for offline tests. After changing the model, re-embed stored cases:

```bash
python -m visionlab.cli rag-reindex
```


Successful jobs write verified cases into `memory_cases` with embeddings.
Negative cases block matching goals before a job starts. Search requires
Postgres + pgvector; SQLite runs are for tests only.

## 8. Job behaviour

- Job state and step state live in Postgres.
- A chain resumes from its last completed step.
- Interrupted jobs are marked failed on API startup.
- Uploads are limited to `VISIONLAB_MAX_UPLOAD_MB` (default 50 MB).
