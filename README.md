# WGO-Bench Egocentric Minibench (`homer_*`)

An agent-ready, cross-platform (**macOS / Linux / Windows**) benchmark repository for evaluating **Argus** and agentic Vision-Language Models on egocentric manipulation subtask segmentation and labeling — derived from Macrodata Labs' [**WGO-Bench**](https://huggingface.co/datasets/macrodata/WGO-Bench).

- **Curated 720p/480p Egocentric Dataset (Hugging Face):** [`Shrey160/WGO-Bench-Ego-720p`](https://huggingface.co/datasets/Shrey160/WGO-Bench-Ego-720p) (`521 MB`, 25 `homer_*` episodes, 470 gold segments)
- **Original Study:** [Segmenting Robot Video into Actionable Subtasks](https://macrodata.co/blog/annotating-robot-video-subtasks#measuring-progress-wgo-bench) (Macrodata Labs, 2026)

---

## 1. Background: Macrodata's WGO-Bench Study

In [*Segmenting Robot Video into Actionable Subtasks*](https://macrodata.co/blog/annotating-robot-video-subtasks), Macrodata Labs introduced **WGO-Bench ("What's Going On" Bench)** to measure how closely off-the-shelf VLMs match human annotators at turning raw robot and egocentric manipulation videos into timestamped, self-contained subtask labels (used for VLA training such as $\pi_{0.5}$ and RT-H).

- **Original Dataset:** 100 episodes (`71.5 min` total, `743` hand-annotated subtask segments across `62` unique task instructions) from three sources:
  - **HomER (Human Egocentric):** 25 episodes (`39.2 min`, `470` segments) — *the hardest split*
  - **DROID (Station-Arm Robot):** 50 episodes (`24.9 min`, `150` segments)
  - **Galaxea R1 Lite (Robot Head-Cam):** 25 episodes (`7.4 min`, `123` segments)
- **Key Finding:** Across 60+ pipeline experiments, packing frames sampled every `0.5 s` (`2 fps`) into **`224px` `4×5` (`20`-frame = `10 s`) contact sheets with burned-in visual timestamps** cut visual token cost by **~12×** while *improving* segmentation accuracy over per-frame images and embedding-similarity baselines.

### Evaluation Criteria

WGO-Bench grades three tasks against human-annotated atomic manipulation events (boundaries placed at completed world-state changes, not motion fragments):

1. **Segmentation (`Segment F1 @ IoU ≥ 0.75`):** Before scoring, the first predicted `start_sec` and last predicted `end_sec` are snapped to the gold episode boundaries to remove ambiguous episode-edge padding. Predicted intervals are matched 1-to-1 to gold intervals at `IoU ≥ 0.75`.
2. **Labeling (`LLM-as-Judge Accuracy`):** A Scale-style LLM judge compares `pred_label` against `gt_label` (given `instruction`) and returns `{"match": true/false}` based on whether the main action, manipulated object, and central target/direction match.
3. **End-to-End (`Semantic E2E F1`):** Same as Segment F1 (`IoU ≥ 0.75`, snapped edges), except a temporal match only counts as a True Positive if it **also passes the LLM-judge labeling check**.

### Original Blog Results (Macrodata Labs)

| Task / Model | Scope | Score | Cost / video-hr |
|---|---|---:|---:|
| **Best Segmentation** — Gemini 3.5 Flash (`224px` sheets + GEPA prompt) | Full 100-ep WGO-Bench | **`0.306` Seg F1** | `$0.86/hr` std (`$0.43/hr` batch) |
| **Best on HomER Split** — Gemini 3.5 Flash | All 25 HomER eps (`470` segs) | **`0.227` Seg F1** (`84/470`) | — |
| **Model Sweep (Base Prompt):** Gemini Robotics ER 1.6 / GPT-5.5 low / Claude Opus 4.8 | Full 100-ep WGO-Bench | `0.245` / `0.233` / `0.168` | — |
| **Best Labeling (Gold Boundaries)** — Gemini 3.5 Flash (prev/curr/next 5-frame sheets) | Full 100-ep WGO-Bench | **`61.0%`** (`453/743`) | — |
| **Best End-to-End** — Segment → Seeded Relabeling | Full 100-ep WGO-Bench | **`0.168` E2E F1** (`78.1%` lbl acc) | `$5.27/hr` std (`$2.64/hr` batch) |
| **One-Pass End-to-End** — Segmentation labels directly | Full 100-ep WGO-Bench | `0.158` E2E F1 (`73.7%` lbl acc) | `$0.86/hr` std (`$0.43/hr` batch) |
| **Fixed-Length Baseline** (`5.77 s` windows, no model) | Full 100-ep WGO-Bench | `0.070` Seg F1 | `$0` |

Segmentation was the primary bottleneck — especially short `<2s` subtasks (`7.4%` recall) and fast bimanual egocentric footage in **HomER (`0.227` F1)**.

---

## 2. What This Repository Is About

This repo isolates the **25 HomER egocentric episodes (`470` gold segments, `39.2 min`)** as a fast, reproducible **egocentric minibench** designed specifically for testing **coding/multimodal agents running inside a harness** (e.g., Antigravity, Claude Code, Codex, Cursor) with our **Argus** dense egocentric annotation schema.

### Data Curation & Packaging

1. **Selective Egocentric Extraction:** Using Parquet row-group range reads (`HfFileSystem` + `pyarrow`), we streamed only the 25 `homer_*` row groups (`0–24`) from `macrodata/WGO-Bench` (`1.09 GB` of raw MP4s, skipping the 75 DROID/Galaxea robot videos).
2. **720p Downscaling & Curated Hugging Face Release:** 11 of the 25 HomER videos were high-bitrate `1080p`/`1440p` (`825 MB` = 74% of total size). Downscaling those 11 files to `1280×720` (`libx264`, CRF 23, `yuv420p`) while keeping the 14 existing `≤720p` videos untouched cut total video size by **53.2%** (`1,113.5 MB` → **`520.9 MB`**). The resulting 25-episode Parquet dataset is hosted at [**`Shrey160/WGO-Bench-Ego-720p`**](https://huggingface.co/datasets/Shrey160/WGO-Bench-Ego-720p).
3. **Pre-Rendered Contact Sheets in Git (`43.1 MB`):** To make this GitHub repo clone-and-run without Git LFS, `ffmpeg`, or Hugging Face downloads, all 25 episodes' **`224px` `4×5` visual-timestamp contact sheets** (`0.5 s` / `2 fps`) and gold annotations (`0.08 MB`) are committed directly in `sheets/` and `data/annotations/`.

### How We Adapted It for Agents in a Harness

- **One-Episode-Per-Subagent Execution:** Macrodata showed that chunking an episode into sequential calls causes severe *split-boundary bias* (`22–39%` false boundaries on sheet edges). In our harness, each subagent receives **all contact sheets for one episode** (`4` to `18` sheets) in a single isolated context, running up to 25 episodes in parallel.
- **Argus Schema → WGO-Bench Adapter:** Subagents emit structured **Argus** JSON (`start`, `end`, `labels: {subtask, verb, object, target, hand}`) using [`prompts/argus_subtask_prompt.md`](prompts/argus_subtask_prompt.md). [`scripts/eval_wgo.py`](scripts/eval_wgo.py) automatically projects Argus outputs to WGO-Bench's `{start_sec, end_sec, subtask}` format and scores them using Python 3.10+ stdlib only.
- **Strict Anti-Leakage Protocol:** [`AGENTS.md`](AGENTS.md) enforces that agents only read `sheets/<episode_id>/` and `data/ego_manifest.json` (for the high-level `instruction`) during inference — never `data/annotations/`.

---

## 3. Our Results (Gemini 4 Neon Low + Argus One-Pass)

Running **Argus one-pass** on all **25 HomER episodes (`470` gold segments)** with **Gemini 4 Neon (Low)** via parallel Antigravity subagents:

| Metric | Argus One-Pass (Gemini 4 Neon Low, All 25 HomER) | Macrodata Best on HomER (Gemini 3.5 Flash) | Macrodata Best E2E (100-ep WGO-Bench) |
|---|---:|---:|---:|
| **Segment F1 (`IoU ≥ 0.75`, snapped)** | **`0.334`** (`143/470` matched, `387` pred) | `0.227` (`84/470` matched) | `0.302` |
| **Label Accuracy (on temporal matches)** | **`95.8%`** (`137/143`) | — | `73.7%` (one-pass) / `78.1%` (relabel) |
| **Semantic E2E F1** | **`0.320`** (Prec `0.354`, Rec `0.291`) | — | `0.158` (one-pass) / `0.168` (relabel) |
| **`<2s` Segment Recall** | **`15.7%`** (`24/153`) | — | `7.4%` (`13/176`) |

- **+`0.107` Segment F1 (+`47.1%` relative)** over Macrodata's best HomER score (`0.334` vs `0.227`), and **~2×** Macrodata's best Semantic E2E F1 (`0.320` vs `0.168`), in a single pass with no relabeling stage.
- **Recall by gold segment duration:** `<2s`: `15.7%` (`24/153`), `2–5s`: `30.1%` (`55/183`), `5–10s`: `38.6%` (`34/88`), `10–20s`: `57.1%` (`16/28`), `≥20s`: `77.8%` (`14/18`).

### Approximate Direct API Token Usage & Cost

Measured from our Gemini 4 Neon Low transcripts (`homer_52`, `homer_40`, `homer_1` — `259.0 s`, `28` sheets, `41` segments), excluding agent harness system-prompt overhead:

- **Input:** `~1,211` tokens / 10s sheet → **`~471,300` tokens / video-hr** (`0.471M`)
- **Output + thinking:** `~212` tokens / segment → **`~120,800` tokens / video-hr** (`0.121M`)

| Model / Pipeline | API Pricing (In / Out per 1M) | Standard API / video-hr | Batch API / video-hr |
|---|---|---:|---:|
| **Argus One-Pass — Gemini 4 Neon Low** | `\$3.00 / \$15.00` | **`~$3.23/hr`** | **`~$1.61/hr`** |
| **Argus One-Pass — Gemini 4 Hydrogen Low** *(projected)* | `\$1.50 / \$7.50` | `~$1.61/hr` | `~$0.81/hr` |
| Macrodata Best E2E *(Gemini 3.5 Flash, Segment → Relabel)* | — | `\$5.27/hr` | `\$2.64/hr` |
| Macrodata Seg-Only *(Gemini 3.5 Flash, one-pass)* | — | `\$0.86/hr` | `\$0.43/hr` |

Full per-episode scorecard: [`context/reference/minibench-results.md`](context/reference/minibench-results.md).

---

## 4. Quickstart (Reproduce on macOS, Linux, or Windows)

```bash
git clone https://github.com/shrey160/WGO_ego_bench_test.git
cd WGO_ego_bench_test
```

1. **Point your agent at [`AGENTS.md`](AGENTS.md)** and ask it to run the 25-episode HomER minibench into `evals/<run_name>/` using [`prompts/argus_subtask_prompt.md`](prompts/argus_subtask_prompt.md).
2. **Score Segmentation F1** (Python 3.10+ stdlib only — no virtualenv needed):
   ```bash
   python scripts/eval_wgo.py evals/<run_name> --export-matches evals/<run_name>/matches.json
   ```
3. **Score Semantic E2E F1** by grading `matches.json` with [`prompts/wgo_judge_prompt.md`](prompts/wgo_judge_prompt.md) → `judge_verdicts.json`:
   ```bash
   python scripts/eval_wgo.py evals/<run_name> --judge-file evals/<run_name>/judge_verdicts.json
   ```

---

## 5. Repository Structure

| Folder | Description |
|---|---|
| [`sheets/`](sheets/README.md) | Pre-rendered `224px` `4×5` visual-timestamp contact sheets for all 25 `homer_*` episodes (`43.1 MB`). |
| [`data/`](data/README.md) | Gold WGO-Bench annotations (`470` segments) and `ego_manifest.json` (raw MP4s `.gitignore`d; pullable on demand). |
| [`prompts/`](prompts/README.md) | Reusable Argus annotation prompt and Macrodata LLM-as-Judge rubric. |
| [`scripts/`](scripts/README.md) | Cross-platform Python scripts for evaluation, contact-sheet generation, HF extraction, 720p downscaling, and HF upload. |
| [`evals/`](evals/README.md) | Saved benchmark runs, including the reference `argus_full25/` Gemini 4 Neon Low run. |
| [`context/`](context/README.md) | Project memory, blog summary, and detailed per-episode results. |

---

## License & Attribution

Annotations and video frames are derived from [`macrodata/WGO-Bench`](https://huggingface.co/datasets/macrodata/WGO-Bench) (Macrodata Labs) and HomER (Toloka), licensed under **CC-BY-NC-SA-4.0**.
