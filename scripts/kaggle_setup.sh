#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
python -m pip install -e .
python -c "import torch; print('CUDA available:', torch.cuda.is_available())"
