# Helper scripts

- `kaggle_setup.sh` — install the package and remove Kaggle's incompatible `torchaudio`
- `kaggle_generate.sh` — run a full generation chain with low-memory settings

These are thin wrappers around the `visionlab` CLI. Do not put business logic
here; add it under `visionlab/core/` instead.
