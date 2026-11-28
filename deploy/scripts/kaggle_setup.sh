#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../.."
# Kaggle ships a torchaudio built for a different CUDA version than our pinned
# torch. transformers imports it eagerly, so remove it; visionlab needs no audio.
python -m pip uninstall -y torchaudio torchao || true
# Kaggle ships SciPy built against NumPy 2.1.x. Pin NumPy first so pip keeps
# a compatible version instead of upgrading to one that breaks SciPy imports.
python -m pip install --upgrade "numpy==2.1.3"
python -m pip install -e .
python -c "import numpy, scipy, torch; print('numpy', numpy.__version__, 'scipy', scipy.__version__, 'cuda', torch.cuda.is_available())"
