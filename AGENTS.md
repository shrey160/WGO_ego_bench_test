# Agent Instructions (`wgo_bench`)

This repository is a cross-platform (**macOS / Linux / Windows**) **25-episode HomER egocentric minibench** derived from [`macrodata/WGO-Bench`](https://huggingface.co/datasets/macrodata/WGO-Bench) for evaluating **Argus** and agentic VLMs on temporal subtask segmentation and labeling.

## How to Reproduce the 25-Episode Minibench

1. **Read episode list & instructions** from [`data/ego_manifest.json`](data/ego_manifest.json) (25 `homer_*` episodes).
2. **Anti-Leakage Invariant (STRICT):**
   - **NEVER read `data/annotations/` during inference.** Only read `sheets/<episode_id>/sheet_*.jpg` and the `instruction` field in `data/ego_manifest.json`.
3. **Run inference per episode:**
   - Follow [`prompts/argus_subtask_prompt.md`](prompts/argus_subtask_prompt.md).
   - Read all contact sheets in `sheets/<episode_id>/` in chronological order (1 episode per subagent/call to avoid cross-episode contamination or split-boundary bias).
   - Write predictions to `evals/<run_name>/<episode_id>.json`.
4. **Score Segmentation F1 (`IoU >= 0.75`, outer-edge snapped):**
   ```bash
   python scripts/eval_wgo.py evals/<run_name> --export-matches evals/<run_name>/matches.json
   ```
   *(Uses Python 3.10+ stdlib only — no virtualenv required.)*
5. **Score Semantic E2E F1 (LLM-as-Judge):**
   - Apply the exact rubric in [`prompts/wgo_judge_prompt.md`](prompts/wgo_judge_prompt.md) to `evals/<run_name>/matches.json`, write verdicts to `evals/<run_name>/judge_verdicts.json`, and run:
   ```bash
   python scripts/eval_wgo.py evals/<run_name> --judge-file evals/<run_name>/judge_verdicts.json
   ```

## Mandatory Context Protocol

1. **At session start:** Read [`context/README.md`](context/README.md) and [`context/state.md`](context/state.md).
2. **At session end (or after major milestones):**
   - Update `context/state.md` in place (**max 150 lines**).
   - Append a dated entry to `context/logs.md` (**strictly append-only**).
   - Update `context/README.md` if files under `context/` change.

## Workspace Layout & Invariants

| Path | Purpose & Rules |
|---|---|
| `sheets/` | Pre-rendered `224px` `4×5` visual-timestamp contact sheets (`0.5 s` / `2 fps`). Treat as read-only. |
| `data/annotations/` | Gold WGO-Bench annotations (`470` segments). **Read-only; never inspect during inference.** |
| `prompts/` | Canonical Argus annotation prompt and WGO-Bench LLM-judge rubric. |
| `scripts/` | Cross-platform Python scripts (`REPO_ROOT`-relative paths; works on macOS, Linux, Windows). |
| `evals/` | Evaluation outputs (e.g., `evals/argus_full25/` reference run). Write new runs to `evals/<run_name>/`. |
| `context/` | Session memory (`README.md`, `state.md`, `logs.md`, `reference/`). |
