# `data/` — Gold Annotations & Manifest

Contains the gold WGO-Bench annotations and episode manifest for the **25 HomER egocentric episodes** (`470` total gold segments).

> **Anti-Leakage Rule:** Agents running inference on this benchmark must **NEVER** read `data/annotations/`. Only read `data/ego_manifest.json` (for episode IDs and high-level `instruction` strings) during inference; `data/annotations/` is read exclusively by `scripts/eval_wgo.py`.

## Contents

- `ego_manifest.json` — List of all 25 `homer_*` episodes, high-level `instruction` strings, segment counts, and file paths.
- `annotations/homer_*.json` — Gold WGO-Bench annotations (`id`, `instruction`, `segments: [{start_sec, end_sec, subtask}]`, `metadata`).
- `videos/` *(gitignored, `521 MB`)* — Optional local MP4s. Not needed to run the contact-sheet minibench. To download them from Hugging Face:
  ```bash
  uv sync
  uv run python scripts/extract_ego_wgo.py
  uv run python scripts/downscale_720p.py   # optional: shrinks 1.09 GB -> 521 MB
  ```
  Or pull the pre-downscaled Parquet directly from [`Shrey160/WGO-Bench-Ego-720p`](https://huggingface.co/datasets/Shrey160/WGO-Bench-Ego-720p).
