# `evals/` — Benchmark Evaluation Runs

Stores per-run prediction JSONs, exported temporal matches, and LLM-judge verdicts.

## Included Reference Runs

- `argus_full25/` — **Full 25-episode HomER Argus one-pass run (Gemini 4 Neon Low):**
  - `homer_*.json` — 25 predicted Argus annotation files (`387` predicted segments total)
  - `matches.json` — `143` temporal matches (`IoU ≥ 0.75`, outer-edge snapped) → **`0.334` Micro Segment F1**
  - `judge_verdicts.json` — `137 / 143` (`95.8%`) LLM-judge matches → **`0.320` Semantic E2E F1**
- `argus_pilot/` — Initial 3-episode pilot (`homer_1`, `homer_40`, `homer_52`: `0.500` Micro Segment F1).

## Adding a New Run

Write your model's 25 prediction files to `evals/<run_name>/homer_*.json`, then score:
```bash
python scripts/eval_wgo.py evals/<run_name> --export-matches evals/<run_name>/matches.json
python scripts/eval_wgo.py evals/<run_name> --judge-file evals/<run_name>/judge_verdicts.json
```
