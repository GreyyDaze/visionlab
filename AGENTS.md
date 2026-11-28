# Project rules (canonical)

These rules apply to every change in this repository. They are the source of
truth for structure, code quality, security, and testing.

## 0. Main goal (non-negotiable)

**Turn a short goal text, with an optional reference image or video, into the
best possible product image and video — automatically — and make the result
usable by any person without technical setup.**

A change is acceptable only if it keeps this chain working end to end:

```
goal (or reference) → generate candidates → score and keep the best
→ optional enhance → image or video → visible progress → download → history
```

For users this means, without exception:

- one clear "Generate" action, not a set of technical choices
- live, plain-English progress while work is happening
- an output file they can immediately download
- results and history that survive a restart
- a clear message when the worker is offline, never a raw error page

Never trade these away for internal convenience. Model choices, speed settings
and deployment details serve this goal; they are not the goal itself.

## 1. Naming and layout

- Project directory: `visionlab`; Python package: `visionlab/` at the repo root.
- One public entry point: `visionlab` CLI in `visionlab/cli/main.py`.
- All implementation lives under `visionlab/`. No scripts at the repo root.
- Folder boundaries, by responsibility:
  - `visionlab/core/` — shared primitives: config, errors, logging, security,
    motion, media, VLMs, generator, critic, GAN.
  - `visionlab/pipelines/` — orchestration: evolve, discover, learn, enhance,
    chains, fetch, inspect.
  - `visionlab/server/` — API, Postgres models, RAG, storage, jobs, settings.
  - `visionlab/cli/` — argument parsing and dispatch only; no business logic.
  - `web/` — React frontend; calls the API only.
  - `deploy/` — Kaggle scripts and notebooks; thin runtime wrappers.
- Generated files go in `data/` (gitignored). Never commit test artifacts.

## 2. No duplicated logic

- A function may exist in exactly one module. If two call sites need it, it is
  imported from the shared module.
- Never copy a helper from a legacy script into the package; port it once.
- `pyproject.toml` is the only dependency source; no `requirements.txt`.
- Model IDs, timeouts and budgets are defined once in `core/config.py`.
- Model sources are resolved through `core.config.resolve_model`; pipelines never
  hardcode Hub URLs or local paths.
- Available generation models live in `core.config.MODEL_REGISTRY`; pipelines use
  `model_spec()` instead of hardcoding model names or step counts.
- Multi-step workflows live in `visionlab/pipelines/chains.py`; every step saves its
  output so a chain can resume from its last completed stage.
- Prefer composition: pipelines call primitives; primitives never call pipelines.

## 3. Security

- Untrusted text (VLM output, web titles, user prompts) is sanitized and
  length-capped before reuse. It is data, never code.
- All subprocess calls use `shell=False`, argument lists, and explicit timeouts.
- Validate media paths, directories and file suffixes through `security.py`.
- Network fetches are restricted to allowed hosts via URL validation.
- Outputs are written atomically (temp file + `os.replace`).

## 4. Reliability

- Fail with typed errors and actionable messages; log context before raising.
- Every command has a timeout; network calls have timeouts.
- Long-running pipelines record structured results (JSON) so runs are auditable.
- No silent fallbacks that hide failures.

## 5. Efficiency

- Load expensive models once per process via `lru_cache`.
- Reuse a single generator pipeline across all candidates in a run.
- Keep VLM calls bounded (`max_new_tokens`) and batch where the API allows.
- Use MPS memory hooks on Apple Silicon; prefer 2-byte weights under 7 GB.

## 6. Tests

- Tests live in `tests/unit/` (pure logic) and `tests/integration/` (I/O, CLI).
- Shared fixtures live in `tests/conftest.py`; no fixture duplication.
- Unit tests must not download models or require the network.
- Integration tests that need models are skipped unless `VISIONLAB_INTEGRATION=1`.
- Run: `python -m unittest discover -s tests -v`.

## 7. Documentation

- `README.md` — setup and CLI usage.
- `docs/ARCHITECTURE.md` — module map and design rules.
- This file — the rules; update it when a rule changes.

## 8. Git commits

Commits are professional, self-contained changes. They record **what changed
and why**, never the conversation that produced them.

- One logical change per commit. Do not mix refactors, features, and fixes.
- Subject line: imperative mood, 50 characters or fewer, no trailing period.
  Example: `Add shared media primitives to visionlab package`
- Body (optional): concise rationale and consequences. No inner monologue, no
  "I tried X then Y", no discussion of prompts, agents, or tool calls.
- No internal jargon, no references to chat sessions, model names as shorthand,
  or phrases such as "as requested", "following our discussion", "fixed bug",
  "WIP", "update", "misc", or emoji.
- Never commit generated artifacts, virtual environments, caches, credentials,
  or large model weights.
- Before committing: run `python -m unittest discover -s tests -v` and note the
  result in the body only if it is meaningful.
- Commits must leave the tree importable and tests passing.
