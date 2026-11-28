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
visionlab/
  core/         config, security, media, motion, models, critic, GAN
  pipelines/    evolve, discover, learn, enhance, chains, fetch, inspect
  server/       API, Postgres, RAG, storage, jobs, settings
  cli/          command-line interface
web/            React + Vite + Tailwind dashboard
render/         Remotion video rendering
deploy/         Kaggle scripts and notebooks
tests/unit/     pure logic, no downloads
tests/integration/  CLI + I/O; model tests opt-in via VISIONLAB_INTEGRATION=1
docs/           architecture, Kaggle, platform setup
AGENTS.md       canonical project rules
```

`data/` and `models/` are runtime folders. The code creates them when needed;
they are not part of the repository.

See [`AGENTS.md`](AGENTS.md) for the rules that govern structure, duplication,
security, reliability, efficiency, tests and docs. See
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the module map.

## Documentation

- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — module map and boundaries
- [`docs/KAGGLE.md`](docs/KAGGLE.md) — Kaggle setup
- [`docs/PLATFORM.md`](docs/PLATFORM.md) — Neon, Supabase Storage, auth, Tailscale
- [`docs/RENDER.md`](docs/RENDER.md) — Remotion Reel rendering

## Deploy helpers

`deploy/scripts/kaggle_setup.sh` installs the package and removes Kaggle's
incompatible `torchaudio`. `deploy/scripts/kaggle_generate.sh` runs a full
generation chain with low-memory settings. `deploy/notebooks/` contains the
ready-to-run Kaggle notebook. These are thin wrappers around the CLI — add
business logic under `visionlab/` only.

## Tests

```bash
python -m unittest discover -s tests -v
VISIONLAB_INTEGRATION=1 python -m unittest discover -s tests -v
```

## Default quality

Dashboard jobs default to **SD 3.5 Medium at 1024px, 25 steps, 3 candidates,
2 rounds**. Its T5 text encoder reads long prompts without CLIP's 77-token
limit. **FLUX.1 schnell** gives the strongest cinematic detail in 4 steps.
SDXL prompts are compacted to survive the 77-token limit. Candidate scoring
uses Qwen2.5-VL on CPU whenever `VISIONLAB_LOW_MEMORY=1` is set (Kaggle's T4
fills up when SD 3.5's text encoders move onto it), otherwise on the GPU. To
override, set `VISIONLAB_CRITIC_DEVICE=cpu|cuda`; for a faster but weaker
critic use `VISIONLAB_CRITIC=smolvlm`. Scoring images are capped at 320px and
token output at 16 so CPU scoring stays short.

Both models are gated at their official Hugging Face repos, so the registry
points to complete, ungated mirrors (`adamo1139/stable-diffusion-3.5-medium-ungated`
and `YuCollection/FLUX.1-schnell-Diffusers`). No `HF_TOKEN` is required.
PixArt and video models use their registered step counts at 768px.

## Quality/size tradeoff

| Capability | Model | Size |
|---|---|---|
| High-quality 1024px stills | SDXL + LCM-LoRA | ~6-7 GB |
| Lighter 1024px stills | PixArt-Sigma | ~3 GB |
| Strong prompt adherence | SD 3.5 Medium | ~8 GB |
| Cinematic detail | FLUX.1 schnell | ~24 GB |
| Better video motion | CogVideoX-2B | ~5 GB |
| Real subject motion | AnimateDiff + SD 1.5 | ~3-4 GB |
| Vision Q&A | SmolVLM-256M | ~0.3-0.6 GB |
| Few-MB generation | DCGAN (64px) | ~3-20 MB |
