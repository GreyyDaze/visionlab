#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../.."
# Kaggle ships a torchaudio built for a different CUDA version than our pinned
# torch. transformers imports it eagerly, so remove it; visionlab needs no audio.
python -m pip uninstall -y torchaudio || true
python -m pip install -e .
python -c "import torch; print('CUDA available:', torch.cuda.is_available())"
