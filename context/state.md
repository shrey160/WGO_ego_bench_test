# Current State (`c:\Phasor\wgo_bench`)

Last updated: 2026-12-10

## Status
- Project folder `c:\Phasor\wgo_bench` and context scaffolding complete.
- Preliminary research on [`macrodata/WGO-Bench`](https://huggingface.co/datasets/macrodata/WGO-Bench) complete.
- **Egocentric subset (`homer_*`) extracted locally** into `c:\Phasor\wgo_bench\data\` via Parquet row-group streaming (`HfFileSystem`), skipping the 75 non-egocentric DROID/Galaxea videos.

## Dataset Findings (`macrodata/WGO-Bench`)
- **Full repo:** `8` files, `1.31 GB` (`1,401,471,722` bytes); all `100` episodes (`743` gold segments) live in `data/annotations.parquet` (`1,401,440,590` bytes, `100` row groups = 1 per episode, MP4 bytes embedded in `video` column).
- **Split breakdown:**
  - `homer_*` (HomER egocentric): **25 episodes**, **470 gold segments** (`63.3%` of all segments), **`1.09 GB`** (`1,167,624,479` bytes) of MP4 video (`~83.3%` of total dataset size). Row groups `0–24`.
  - `robointer_*` (DROID station-arm): 50 episodes.
  - `galaxea_*` (Galaxea R1 Lite head-cam): 25 episodes.

## Local Artifacts
- `data/videos/`: 25 `homer_*.mp4` files (**`520.90 MB`** — all 11 >720p videos downscaled to `1280×720` via `libx264` CRF 23, saving `592.63 MB` / `53.2%`).
- `data/annotations/`: 25 `homer_*.json` files (`id`, `instruction`, `segments`, `metadata`, `video_file`, `video_bytes`).
- `data/ego_manifest.json`: Summary manifest of all 25 extracted egocentric episodes.
- `ego_dataset/`: Standalone Hugging Face-style Parquet dataset (`data/annotations.parquet`, `521.03 MB`, 25 episodes / 470 segments, all ≤720p; plus `README.md` and `summary.json`). **Uploaded to Hugging Face:** [`Shrey160/WGO-Bench-Ego-720p`](https://huggingface.co/datasets/Shrey160/WGO-Bench-Ego-720p).
- `scripts/`: `inspect_wgo_bench.py`, `extract_ego_wgo.py`, `downscale_720p.py`, `build_ego_parquet.py`.
- `.venv/`: `uv` Python 3.14 environment with `pyarrow`, `huggingface_hub`, `fsspec`, `aiohttp`, `requests`.

## Full 25-Episode HomER Minibench Results (`evals/argus_full25/`)
- **Setup:** Argus dense schema on `224px` `4×5` visual-timestamp contact sheets (`0.5 s` / `2 fps`), one-pass per episode via Antigravity subagents (**Gemini 4 Neon Low**).
- **Segment F1 (`IoU ≥ 0.75`, snapped):** **`0.334`** (`143/470` gold matched, `387` pred; Prec `0.370`, Rec `0.304`) — **+`0.107` (+`47.1%` relative) over Macrodata's `0.227` HomER baseline** (`84/470` matched).
- **LLM-Judge Label Accuracy:** **`95.8%`** (`137/143` temporal matches).
- **Semantic E2E F1:** **`0.320`** (Prec `0.354`, Rec `0.291`) — vs Macrodata's `0.158` one-pass / `0.168` seeded-relabel E2E F1.
- **Full scorecard:** See [`context/reference/minibench-results.md`](reference/minibench-results.md).

## Next Steps
- Compare additional models (e.g., Gemini 4 Hydrogen Low, Flash, Pro) or prompt/resolution variants on the same 25-episode HomER minibench using `scripts/eval_wgo.py`.
