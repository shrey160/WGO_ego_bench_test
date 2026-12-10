# `scripts/` — Cross-Platform Benchmark & Data Scripts

All scripts resolve paths relative to the repository root (`Path(__file__).resolve().parent.parent`) and work identically on **macOS, Linux, and Windows**.

| Script | Dependencies | Purpose |
|---|---|---|
| [`eval_wgo.py`](eval_wgo.py) | **Python 3.10+ stdlib only** | Official WGO-Bench scorer (`Segment F1 @ IoU ≥ 0.75`, outer-edge snapping, duration-bucket recall, Argus JSON adapter, `--export-matches`, and `--judge-file` for Semantic E2E F1). |
| [`make_contact_sheets.py`](make_contact_sheets.py) | `pillow`, `ffmpeg` | Generates `224px` `4×5` (`20`-frame) visual-timestamp contact sheets from `data/videos/` into `sheets/`. |
| [`extract_ego_wgo.py`](extract_ego_wgo.py) | `huggingface_hub`, `pyarrow`, `fsspec` | Streams only the 25 `homer_*` row groups from `macrodata/WGO-Bench` on Hugging Face into `data/videos/` and `data/annotations/`. |
| [`downscale_720p.py`](downscale_720p.py) | `ffmpeg` | Downscales >720p MP4s in `data/videos/` to `1280×720` (`libx264`, CRF 23, `yuv420p`) and updates `data/ego_manifest.json`. |
| [`build_ego_parquet.py`](build_ego_parquet.py) | `pyarrow` | Packages `data/videos/` + `data/annotations/` into a standalone Hugging Face-style Parquet dataset in `ego_dataset/`. |
| [`upload_hf_dataset.py`](upload_hf_dataset.py) | `huggingface_hub` | Uploads `ego_dataset/` to Hugging Face using `HUGGING_FACE_TOKEN` from `.env` (see `.env.example`). |
