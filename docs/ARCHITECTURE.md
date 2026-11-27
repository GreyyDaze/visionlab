# Architecture

Folders are named by responsibility, not by front/back.

```
visionlab/
  core/         reusable primitives
  pipelines/    workflows built from primitives
  server/       API, database, RAG, storage, jobs
  cli/          terminal interface
  web/          browser interface
deploy/         Kaggle scripts and notebooks
tests/          unit and integration tests
docs/           documentation
AGENTS.md       canonical rules
```

## Boundaries

**`visionlab/core/`**
- `config.py` — settings, model registry, paths
- `security.py` — validation, sanitization, safe subprocess, atomic writes
- `media.py` — ffmpeg, frames, video clips
- `motion.py` — motion timeline, sharpness
- `vlm.py`, `vlm_qwen.py` — vision-language models
- `generator.py` — image and animation generators
- `critic.py` — candidate scoring
- `gan.py` — small trainable GAN

**`visionlab/pipelines/`**
- `evolve.py`, `discover.py`, `enhance.py`, `inspect.py`
- `chains.py`, `fetch.py`

**`visionlab/server/`**
- `api.py` — FastAPI endpoints
- `db.py` — Postgres tables
- `rag.py` — semantic memory with pgvector
- `storage.py` — Supabase Storage
- `service.py` — job workers
- `settings.py` — environment configuration

**`visionlab/cli/`** — command parsing and dispatch.

**`web/`** — React/Vite/Tailwind frontend. Calls the API only.

**`deploy/`** — Kaggle setup scripts and notebooks. Thin wrappers only.

## Dependency direction

```
core → pipelines → server → cli / web
```

`deploy/` wraps the whole system. Nothing imports upward.

## Design rules

1. No training of the large models; pretrained weights are composed.
2. Untrusted text is data, never code.
3. Validated paths, URLs, shell-free subprocess with timeouts, atomic writes.
4. Typed errors and structured logging.
5. Models load once per process via `lru_cache`.
6. Job and chain state live in Postgres, not in process memory.
