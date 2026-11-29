# Running visionlab on Kaggle (free tier)

Kaggle provides 30 GPU-hours per week, ~29 GB RAM, and fast Hugging Face
downloads. Phone verification is required to enable the GPU.

## Connect the dashboard

Run `visionlab.ipynb` from top to bottom. Its tunnel cell prints a **Worker URL**
that changes every Kaggle session. In the local dashboard open **Settings**:

1. Paste the Worker URL under **Connection → Worker URL** and click Save & reconnect.
2. Paste the `DASHBOARD_TOKEN` secret under **Access → Dashboard token**.

No file edit or dev-server restart is needed. If the tunnel expires, rerun the
notebook and paste the new URL again. The dashboard stores both values only in
this browser.

## 1. Create the notebook

1. Sign in to Kaggle → **New Notebook** → **New Code Notebook**.
2. In **Settings**, set Accelerator to **GPU T4 ×2** or **GPU P100**.
3. In the first cell, clone this repository:

```python
!git clone https://github.com/GreyyDaze/visionlab.git /kaggle/working/visionlab
%cd /kaggle/working/visionlab
```

## 2. Install

```python
!bash deploy/scripts/kaggle_setup.sh
```

## 3. Generate

```python
!bash deploy/scripts/kaggle_generate.sh
```

Optional: set a different product goal before generating:

```python
import os
os.environ["GOAL"] = "studio product photo of a linen shirt on a hanger, natural light"
!bash deploy/scripts/kaggle_generate.sh
```

Optional: use the stronger Qwen2.5-VL critic instead of SmolVLM. This adds a
larger model download but gives real reference-match and appeal ratings:

```python
import os
os.environ["VISIONLAB_CRITIC"] = "qwen"
!bash deploy/scripts/kaggle_generate.sh
```

Optional: also generate true subject motion with AnimateDiff (slower, more
downloads):

```python
import os
os.environ["WITH_ANIMATE"] = "1"
!bash deploy/scripts/kaggle_generate.sh
```

## 4. Retrieve outputs

Outputs land in `data/` inside the notebook. Download from the **Output**
panel, or save them to Kaggle Dataset/Drive for persistence. Kaggle keeps at
most 20 GB of saved output per notebook version.

## Named models and chains

```python
!python -m visionlab.cli evolve --goal "..." --model sdxl-lcm --out data/product.png
!python -m visionlab.cli enhance --image data/product.png --goal "polish details" --out data/polished.png
!python -m visionlab.cli run --chain quality-polish --goal "premium ceramic mug" --model sdxl-lcm --out-dir data
```

Chains save progress in `data/<chain>_state.json` and skip completed steps on
re-run. Use `--size 768` on the T4 if 1024px runs out of memory.

## Live progress in Kaggle

The notebook starts a monitor that prints each new job and every step change
as it happens. To run it standalone:

```bash
bash deploy/scripts/kaggle_monitor.sh
```

## Troubleshooting

If you see `PyTorch and TorchAudio were compiled with different CUDA versions`,
Kaggle's preinstalled `torchaudio` does not match the pinned PyTorch. Remove it:

```python
!pip uninstall -y torchaudio
```

`visionlab` does not use audio. `kaggle_setup.sh` now does this automatically.

### CUDA out of memory at 1024px

The T4 has ~15 GB VRAM. `kaggle_generate.sh` enables sequential CPU
offload for the generator and keeps the VLM on CPU, which fits 1024px. If it
still runs out of memory, lower the resolution:

```python
!python -m visionlab.cli evolve --goal "..." --out data/product.png --size 768 --steps 25
```

## Notes

- Session limit is 12 hours; the default script finishes well within that.
- Model weights are downloaded by diffusers on first run and cached for the
  session. No git-lfs or `visionlab fetch` is needed on Kaggle.
- To use a private repository instead, generate a Kaggle secret token and
  clone with `https://<token>@github.com/...`.
