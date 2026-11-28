#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../.."
mkdir -p data

export VISIONLAB_CRITIC="${VISIONLAB_CRITIC:-smolvlm}"
export VISIONLAB_LOW_MEMORY="${VISIONLAB_LOW_MEMORY:-1}"
export VISIONLAB_VLM_CPU="${VISIONLAB_VLM_CPU:-1}"
export PYTORCH_CUDA_ALLOC_CONF="${PYTORCH_CUDA_ALLOC_CONF:-expandable_segments:True}"

GOAL="${GOAL:-premium studio product photo of an ivory ceramic mug, soft diffused lighting, clean minimal background, high detail}"
PROMPT="${PROMPT:-a ceramic coffee mug slowly rotating on a marble table}"

python -m visionlab.cli evolve \
  --goal "$GOAL" \
  --out data/product.png \
  --rounds 2 --candidates 3 --size 1024 --steps 25 --seed 7

python -m visionlab.cli video \
  --image data/product.png \
  --out data/product_reel.mp4 \
  --duration 4 --size 1080x1920 --motion zoom-in

if [ "${WITH_ANIMATE:-0}" = "1" ]; then
  python -m visionlab.cli animate \
    --prompt "$PROMPT" \
    --out data/product_animate.mp4 \
    --frames 16 --steps 25 --size 512 --fps 8 --seed 7
fi

ls -lh data
