# visionlab

Local image/video generation and understanding, built as a clean Python package.
No model training: pretrained open models are composed through shared primitives.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

`pyproject.toml` is the only dependency source. Generated files belong in
`data/` (gitignored).

## CLI

Fetch weights with git-lfs instead of the Hub downloader (set
`VISIONLAB_MODEL_DIR` to change the destination):

```bash
visionlab fetch --model pixart --model animatediff --model sd15
visionlab fetch --all
```

Generated pipelines prefer a local clone in `models/<name>` and fall back to
the Hub repo id when no local directory exists. Set `HF_HUB_OFFLINE=1` to
guarantee no network access during generation.

```bash
visionlab discover --query "minimal ceramic mug product video" --out reference.png
visionlab evolve   --goal "clean studio mug, soft lighting" \
                   --reference reference.png --out evolved.png \
                   --model sdxl-lcm --rounds 2 --candidates 4
visionlab enhance  --image evolved.png --goal "polish the glaze and light" \
                   --out enhanced.png --strength 0.3
visionlab run      --chain quality-polish --goal "premium ceramic mug" \
                   --model sdxl-lcm --out-dir data
visionlab video    --image evolved.png --out product_video.mp4 --motion pan-right
visionlab animate  --prompt "a mug slowly rotating" --out rotating.mp4
visionlab learn    --video clip.mp4 --out concept.png
visionlab remix    --concept concept.json --out remix.png
visionlab watch    --video clip.mp4 --question "What changed?" --summary
visionlab motion   --video clip.mp4
visionlab gan-train --data ./data/images --out generator.pt
visionlab gan-sample --checkpoint generator.pt --out samples.png
```

For stronger candidate scoring, select Qwen2.5-VL as the critic before running:

```bash
export VISIONLAB_CRITIC=qwen
visionlab evolve --goal "clean studio mug, soft lighting" --out product.png
```

The default critic remains SmolVLM-256M; Qwen2.5-VL-3B is a larger download.

## Structure

```
src/visionlab/
  config.py, errors.py, logging_config.py, security.py, _compat.py
  motion.py, media.py, vlm.py, vlm_qwen.py, generator.py, critic.py
  models/gan.py
  pipelines/evolve.py, discover.py, inspect.py, enhance.py, chains.py, fetch.py
  platform/api.py, db.py, rag.py, service.py, settings.py, storage.py
  cli.py
tests/unit/           pure logic, no downloads
tests/integration/    CLI + I/O; model tests opt-in via VISIONLAB_INTEGRATION=1
scripts/              Kaggle setup and generation helpers
notebooks/            ready-to-run Kaggle notebook
web/                  React + Vite + Tailwind dashboard
docs/                 architecture, Kaggle, platform setup
data/                 generated outputs (gitignored)
models/               local model clones (gitignored)
AGENTS.md             canonical project rules
```

See [`AGENTS.md`](AGENTS.md) for the rules that govern structure, duplication,
security, reliability, efficiency, tests and docs. See
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the module map.

## Tests

```bash
python -m unittest discover -s tests -v
VISIONLAB_INTEGRATION=1 python -m unittest discover -s tests -v
```

## Quality/size tradeoff

| Capability | Model | Size |
|---|---|---|
| High-quality 1024px stills | SDXL + LCM-LoRA | ~6-7 GB |
| Lighter 1024px stills | PixArt-Sigma | ~3 GB |
| Real subject motion | AnimateDiff + SD 1.5 | ~3-4 GB |
| Vision Q&A | SmolVLM-256M | ~0.3-0.6 GB |
| Few-MB generation | DCGAN (64px) | ~3-20 MB |
