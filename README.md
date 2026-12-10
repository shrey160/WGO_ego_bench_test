# WGO-Bench Egocentric Minibench

> A lightweight, cross-platform (**macOS · Linux · Windows**) benchmark for evaluating **Argus** and agentic VLMs on the **25 HomER egocentric videos** (`470` subtasks, `39.2 min`) from Macrodata Labs' [WGO-Bench](https://huggingface.co/datasets/macrodata/WGO-Bench).

🔗 **[Original Blog (Macrodata Labs)](https://macrodata.co/blog/annotating-robot-video-subtasks#measuring-progress-wgo-bench)** · 🤗 **[Curated 720p/480p Dataset](https://huggingface.co/datasets/Shrey160/WGO-Bench-Ego-720p)** · 📊 **[Full Per-Episode Results](context/reference/minibench-results.md)**

---

## Why This Repo Exists

In [*Segmenting Robot Video into Actionable Subtasks*](https://macrodata.co/blog/annotating-robot-video-subtasks), Macrodata Labs benchmarked VLMs on **100 manipulation videos** (`743` hand-annotated subtasks across **HomER** egocentric, **DROID**, and **Galaxea**).

Their two biggest findings:
1. **20-frame contact sheets cut cost ~12×** — packing `224px` frames sampled every `0.5 s` (`2 fps`) into `4×5` grids with burned-in timestamps beat per-frame images on both cost and accuracy.
2. **Egocentric video is the hardest split** — fast hand motion and `<2s` subtasks dropped their best model (Gemini 3.5 Flash) to **`0.227` Segment F1** on HomER (vs. `0.306` overall and `0.589` on Galaxea).

This repo turns those **25 HomER egocentric episodes** into a clone-and-run minibench so anyone can point a coding/multimodal agent at it and benchmark a model in minutes — **no Hugging Face download, no `ffmpeg`, and no pip installs required**.

---

## How It's Graded

Every run is scored with Macrodata's exact protocol via [`scripts/eval_wgo.py`](scripts/eval_wgo.py):

- **Segment F1 (`IoU ≥ 0.75`)** — First/last predicted timestamps are snapped to gold episode edges, then matched 1-to-1 at `IoU ≥ 0.75`.
- **Label Accuracy (LLM-as-Judge)** — Matched segments are graded with Macrodata's Scale-style rubric (`{"match": true/false}` on action, object, and target/direction).
- **Semantic E2E F1** — A segment counts only if it passes **both** `IoU ≥ 0.75` and the LLM judge.

---

## Results & API Cost

We tested **Argus one-pass** on all **25 HomER episodes** using **Gemini 4 Neon (Low)** via parallel subagents (1 episode per subagent, reading all pre-rendered `224px` `4×5` contact sheets in one context):

| Pipeline | HomER Seg F1 | Label Acc *(on matches)* | Semantic E2E F1 | `<2s` Recall | Est. API Cost / hr *(Std / Batch)* |
|---|---:|---:|---:|---:|---:|
| **Argus One-Pass — Gemini 4 Neon (Low)** | **`0.334`** *(143/470)* | **`95.8%`** *(137/143)* | **`0.320`** | **`15.7%`** | **`~$3.23` / `~$1.61`** |
| **Argus One-Pass — Gemini 4 Hydrogen (Low)** *(cost est.)* | *TBD* | *TBD* | *TBD* | *TBD* | `~$1.61` / `~$0.81` |
| Macrodata Best on HomER *(Gemini 3.5 Flash)* | `0.227` *(84/470)* | — | — | `7.4%` *(100-ep)* | `$0.86` / `$0.43` *(seg-only)* |
| Macrodata Best E2E *(Gemini 3.5 Flash, Segment → Relabel)* | `0.302` *(100-ep)* | `78.1%` *(100-ep)* | `0.168` *(100-ep)* | `7.4%` *(100-ep)* | `$5.27` / `$2.64` |

> **Token footprint (Gemini 4 Neon Low, direct API):** `~471k` input tokens + `~121k` output/thinking tokens per hour of video (`~1,211` input tokens per 10s sheet, `~212` output tokens per segment).

---

## What We Built & Modified for Agents

- **Curated 720p/480p Dataset:** Streamed only the 25 `homer_*` videos from `macrodata/WGO-Bench` and downscaled the 11 high-bitrate `1080p`/`1440p` files to `1280×720`, cutting size by **53%** (`1.09 GB` → `521 MB`). Published at [`Shrey160/WGO-Bench-Ego-720p`](https://huggingface.co/datasets/Shrey160/WGO-Bench-Ego-720p).
- **Pre-Rendered Contact Sheets in Git (`43 MB`):** All 25 episodes' `224px` `4×5` visual-timestamp sheets live directly in [`sheets/`](sheets/README.md) — ready to read immediately after `git clone`.
- **Harness-Friendly Setup:**
  - One episode per subagent (avoids Macrodata's split-boundary bias).
  - Argus JSON (`start`, `end`, `labels`) is auto-adapted to WGO-Bench by `scripts/eval_wgo.py`.
  - Strict anti-leakage rule in [`AGENTS.md`](AGENTS.md): agents never read `data/annotations/` during inference.

---

## Quickstart

```bash
git clone https://github.com/shrey160/WGO_ego_bench_test.git
cd WGO_ego_bench_test
```

1. **Run your agent** — Point it at [`AGENTS.md`](AGENTS.md) and [`prompts/argus_subtask_prompt.md`](prompts/argus_subtask_prompt.md), writing outputs to `evals/<run_name>/homer_*.json`.
2. **Score Segmentation F1** *(Python 3.10+ stdlib only — no virtualenv needed)*:
   ```bash
   python scripts/eval_wgo.py evals/<run_name> --export-matches evals/<run_name>/matches.json
   ```
3. **Score Semantic E2E F1** — Grade `matches.json` with [`prompts/wgo_judge_prompt.md`](prompts/wgo_judge_prompt.md) → `judge_verdicts.json`, then run:
   ```bash
   python scripts/eval_wgo.py evals/<run_name> --judge-file evals/<run_name>/judge_verdicts.json
   ```

---

## Repo Map

| Folder | What's Inside |
|---|---|
| [`sheets/`](sheets/README.md) | Pre-rendered `224px` `4×5` visual-timestamp contact sheets for all 25 episodes (`43 MB`) |
| [`data/`](data/README.md) | Gold WGO-Bench annotations (`470` segments) & `ego_manifest.json` |
| [`prompts/`](prompts/README.md) | Reusable Argus annotation prompt & WGO-Bench LLM-judge rubric |
| [`scripts/`](scripts/README.md) | Cross-platform evaluation, sheet generation, HF extraction, and upload scripts |
| [`evals/`](evals/README.md) | Saved benchmark runs (includes our `argus_full25/` Gemini 4 Neon Low baseline) |
| [`context/`](context/README.md) | Research notes, blog summary, and per-episode scorecard |

---

## License & Attribution

Derived from [`macrodata/WGO-Bench`](https://huggingface.co/datasets/macrodata/WGO-Bench) (Macrodata Labs) and HomER (Toloka). Licensed under **CC-BY-NC-SA-4.0**.
