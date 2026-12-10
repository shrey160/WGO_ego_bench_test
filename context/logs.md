# Work Log (`c:\Phasor\wgo_bench`)

> Strictly append-only. Add new dated entries at the bottom.

## 2026-12-10 18:17 IST — Workspace & Context Scaffolding
- Created `c:\Phasor\wgo_bench\` with `AGENTS.md` and `context/` (`README.md`, `context.md`, `state.md`, `logs.md`).
- Registered `wgo_bench/` in root `c:\Phasor\AGENTS.md`.

## 2026-12-10 18:35 IST — WGO-Bench Research & Egocentric (`homer_*`) Extraction
- Inspected `macrodata/WGO-Bench` on Hugging Face (`scripts/inspect_wgo_bench.py`): `8` files, `1.31 GB` total (`data/annotations.parquet` = `1,401,440,590` bytes, `100` episodes / `100` row groups, `743` gold segments; saved `context/reference/hf-readme.md` and `context/reference/hf-tree.json`).
- Created `uv` venv at `wgo_bench/.venv` with `pyarrow`, `huggingface_hub`, `fsspec`, `aiohttp`, `requests`.
- Streamed only the `25` egocentric `homer_*` row groups (`0–24`) via `HfFileSystem` (`scripts/extract_ego_wgo.py`), extracting:
  - `25` MP4 videos in `data/videos/` totaling **`1.09 GB`** (`1,167,624,479` bytes)
  - `25` JSON annotations in `data/annotations/` (`470` gold segments total)
  - `data/ego_manifest.json`

## 2026-12-10 18:43 IST — Downscaled >720p Videos & Built Standalone Egocentric Parquet Dataset
- Ran `scripts/downscale_720p.py` on `data/videos/`: downscaled all `11` >720p videos (`10` at `1920×1080`, `1` at `2560×1440`) to `1280×720` (`libx264`, CRF 23, `yuv420p`). Total size dropped from **`1,113.53 MB` → `520.90 MB`** (**`592.63 MB` saved, `53.2%` smaller**).
- Ran `scripts/build_ego_parquet.py` to package all `25` ≤720p egocentric (`homer_*`) episodes (`470` segments) into a standalone Parquet dataset at `ego_dataset/data/annotations.parquet` (**`521.03 MB`**), with `ego_dataset/README.md` and `ego_dataset/summary.json`.

## 2026-12-10 19:05 IST — Macrodata WGO-Bench Blog Research & Minibench Notes
- Fetched full blog post (`https://macrodata.co/blog/annotating-robot-video-subtasks`) to `context/reference/macrodata-blog-raw.txt` (`53,783` chars).
- Synthesized key findings for the 25-episode HomER Argus minibench in `context/reference/wgo-bench-blog-summary.md` (HomER baseline `0.227` Segment F1, exact `IoU >= 0.75` + outer-edge snapping + LLM-judge rubric, GEPA `completed_events_duration_prior_v1` prompt, contact-sheet vs. chunking findings, and Argus-to-WGO-Bench mapping notes).

## 2026-12-10 19:11 IST — Argus 20-Frame Contact-Sheet Pilot (3 HomER Episodes)
- Built `scripts/make_contact_sheets.py` (`4×5` `20`-frame sheets at `0.5 s` / `2 fps`, `224px` tiles, burned-in top-left timestamps) and `scripts/eval_wgo.py` (exact WGO-Bench `IoU >= 0.75` + outer-edge snapping + Argus adapter + duration-bucket recall + LLM-judge E2E support).
- Ran 3 parallel Antigravity subagents (`homer_52`, `homer_40`, `homer_1`) writing Argus JSONs to `evals/argus_pilot/`.
- **Pilot Scorecard:** **`0.500` micro Segment F1** (`20/39` gold, `20/41` pred; `homer_1` = `0.524`, `homer_40` = `0.615`, `homer_52` = `0.167`; `<2s` recall = `33.3%`), strongly outperforming Macrodata's published `0.227` HomER baseline.

## 2026-12-10 19:19 IST — Full 25-Episode HomER Argus Minibench Complete
- Generated `224px` `4×5` visual-timestamp contact sheets for all `25` HomER episodes (`sheets/`).
- Ran Argus across all `25` episodes (`evals/argus_full25/`) via parallel Antigravity subagents (Gemini 4 Neon Low) and ran the WGO-Bench LLM-as-Judge rubric on all `143` temporal matches (`evals/argus_full25/judge_verdicts.json`).
- **Final 25-Episode HomER Scorecard:** **`0.334` Micro Segment F1** (`143/470` gold matched vs Macrodata's `0.227` / `84/470`), **`95.8%`** (`137/143`) label accuracy on temporal matches, **`0.320` Semantic E2E F1** (`<2s` recall `15.7%` vs `7.4%` in blog). Saved full table to `context/reference/minibench-results.md`.

## 2026-12-10 19:25 IST — Logged Neon Low API Cost & Readied Repo for GitHub
- Logged measured Gemini 4 Neon Low token usage (`~471.3k` input + `~120.8k` output/thinking per video-hr → **`~$3.23/hr` standard / `~$1.61/hr` batch**) in `context/reference/minibench-results.md`.
- Made all scripts in `scripts/` cross-platform (`REPO_ROOT = Path(__file__).resolve().parent.parent`, macOS/Linux/Windows font fallback) and removed one-off scratch scripts.
- Added `pyproject.toml`, `.gitignore` (excludes `data/videos/`, `ego_dataset/`, `.venv/` so repo is `~43.5 MB` with pre-rendered `sheets/` included), `prompts/argus_subtask_prompt.md`, `prompts/wgo_judge_prompt.md`, root `README.md`, and OS-agnostic `AGENTS.md`.

## 2026-12-10 19:33 IST — Uploaded Curated 720p/480p Dataset to Hugging Face
- Added `.env` to `.gitignore` and created `scripts/upload_hf_dataset.py` (reads `HUGGING_FACE_TOKEN` from `.env` without printing it).
- Uploaded `ego_dataset/` (`data/annotations.parquet`, `521.03 MB`, 25 `homer_*` episodes / 470 segments) to `https://huggingface.co/datasets/Shrey160/WGO-Bench-Ego-720p` and linked it in `README.md`.
