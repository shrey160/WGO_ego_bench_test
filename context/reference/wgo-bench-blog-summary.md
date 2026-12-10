# Macrodata WGO-Bench Blog Summary & Argus Minibench Notes

- **Source:** [Segmenting Robot Video into Actionable Subtasks](https://macrodata.co/blog/annotating-robot-video-subtasks#measuring-progress-wgo-bench) (Macrodata Labs, Jun 25, 2026)
- **Raw text archive:** [`macrodata-blog-raw.txt`](macrodata-blog-raw.txt)
- **Goal for `wgo_bench/`:** Use the **25 HomER egocentric episodes** (`470` gold segments, `39.2 min` total) as a local **minibench** to evaluate agentic models (e.g., Gemini 4 Hydrogen Low on Antigravity) using **Argus** (and/or contact-sheet / native-video pipelines) against WGO-Bench's exact scoring protocol.

---

## 1. Benchmark Composition (HomER vs. Full WGO-Bench)

| Section | Type | Viewpoint | Episodes | Unique Tasks | Total Duration | Avg Ep Len | Gold Segments |
|---|---|---|---:|---:|---:|---:|---:|
| **HomER (our minibench)** | Human | Egocentric | **25** | 17 | **39.2 min** | 94.0 s | **470** |
| DROID | Robot | External arm cam | 50 | 26 | 24.9 min | 29.9 s | 150 |
| Galaxea | Robot | Robot head cam | 25 | 19 | 7.4 min | 17.7 s | 123 |
| **Total** | Mixed | Mixed | 100 | 62 | 71.5 min | 42.9 s | 743 |

- **HomER is the hardest split** in WGO-Bench: best Segment F1 on HomER is **`0.227`** (`84` matches / `470` gold segments), compared to `0.292` on DROID and `0.589` on Galaxea (`0.306` overall).
- **Why HomER is hard:** Fast hand motion, high concentration of `<2s` subtasks (only `7.4%` recall across WGO-Bench: `13/176` matched), and concurrent bimanual actions (left and right hands acting simultaneously).

---

## 2. Annotation Protocol
- **Atomic completed manipulation events:** One subtask = one completed world-state change (object held/released, reaches new location, door/lid opens/closes, tool starts/stops affecting surface, contents poured/transferred).
- **No motion fragments:** Do not split approach, grasp adjustment, hesitation, small repositioning, or retreat into separate segments unless the world state changes.
- **Self-contained labels:** Never refer to prior actions; explicitly name the manipulated object and target/destination (e.g., `"put the cup on the table next to the bowl"`, not `"put the cup down"`).

---

## 3. Exact Grading Protocol (for Local Minibench Evaluator)

1. **Segmentation — Segment F1 (`IoU ≥ 0.75`):**
   - Snap the **first predicted `start_sec`** and **last predicted `end_sec`** to the gold episode boundaries before scoring (removes ambiguous episode-edge padding).
   - A predicted interval is a **TP** if it matches a gold segment with `IoU >= 0.75` (one-to-one); unmatched predictions = FP; unmatched gold = FN.
2. **Labeling (Gold Boundaries) — LLM-as-Judge Accuracy:**
   - Model receives fixed gold `[start_sec, end_sec]` and predicts one label per segment.
   - Scored by an LLM judge (`gemini-3.5-flash` in the blog) returning `{"match": true/false}` given `gt_label`, `pred_label`, and `instruction`:
     - **Accept:** same manipulation event / world-state change; correct main action, main object, and central source/destination/direction; synonyms and slightly less detail OK if still useful.
     - **Reject:** wrong action, wrong main object, flipped/wrong source/destination/direction, different event, too vague, or hallucinated important object/action.
     - **Ignore:** grammar, minor wording differences, timing.
3. **End-to-End — Semantic E2E F1:**
   - Same as Segment F1 (`IoU ≥ 0.75`, snapped outer edges), except a temporal match only counts as a TP if it **also passes the LLM-judge labeling test**.

---

## 4. Key Experimental Findings (60+ Experiments)

### Baseline & Best Scores (Full 100-Episode WGO-Bench)
| Task | Method | Score |
|---|---|---:|
| Segmentation baseline | Fixed `5.77 s` windows (no model) | `0.070` F1 |
| Caption-embedding / frame-embedding splits | Cosine similarity drops | `0.081`–`0.109` F1 (`0.007` direct emb) |
| Per-frame timestamped images (`0.5 s`) | Individual images + text timestamps | `0.193` F1 (`$0.188/min`) |
| Contact sheets (text timestamp map) | `4×5` (`20` frames, `0.5 s`), text map | `0.201` F1 (`$0.0158/min`, ~12× cheaper) |
| Contact sheets + **visual timestamps** | Timestamps drawn directly on tiles | `0.263` F1 |
| Contact sheet sweep (`224px` tiles) | `224px` tiles, `0.5 s`, `20` frames/sheet | `0.290` F1 |
| **Best Segmentation (GEPA prompt)** | `completed_events_duration_prior_v1` (Gemini 3.5 Flash) | **`0.306` F1** (`0.227` on HomER) |
| **Best Labeling (gold boundaries)** | Prev / Current / Next `5`-frame sheets (Gemini 3.5 Flash) | **`61.0%`** (`453/743`) |
| **Best End-to-End** | Segment → **seeded relabeling** (prev/curr/next sheets) | **`0.168` E2E F1** (`78.1%` label acc on temporal matches) |

### Model Sweep (Segmentation F1, `224px` Contact Sheets)
- **Gemini 3.5 Flash:** `0.290` (baseline prompt; `0.306` with GEPA)
- **Gemini Robotics ER 1.6:** `0.245`
- **GPT-5.5 low / GPT-5.4 low:** `0.233`
- **Gemini 3.1 Pro Preview:** `0.232`
- **Gemini 3 Flash Preview:** `0.210`
- **Claude Opus 4.8 / Sonnet 4.6:** `0.168` / `0.146`
- **Open-source (Qwen 3.5 Plus, Gemma 4 26B):** `0.141` / `0.057` (tend to over-segment)

### Critical Design Lessons
- **Single full-episode call > chunked calls:** Splitting an episode into sequential sheet calls caused strong **split-boundary bias** (`22.2%–38.8%` of predicted boundaries landed on sheet edges vs `8.9%–12.4%` gold), even with 2-frame overlap and previous-segment context.
- **Visual timestamps > text maps / tile IDs:** Drawing timestamps directly on tiles (`0.263` F1) beat text maps (`0.201`), tile IDs (`0.231`), and visual+text combined (`0.212`).
- **Resolution sweet spot for contact sheets:** `224px` tiles (`0.290`) beat `320px` (`0.231`), `448px` (`0.237`), and `640px` (`0.259`).
- **Cost (Gemini 3.5 Flash):** Segmentation-only = `$0.86/hr` (`$0.43/hr` batch); Segmentation + Seeded Relabeling = `$5.27/hr` (`$2.64/hr` batch).
- **Failure modes:**
  - *Segmentation:* Short segments `<2s` (`7.4%` recall), especially in HomER (`0.227` F1).
  - *Labeling (on temporal matches):* Verb accuracy is `92.0%`, tool/surface `94.2%`, object `89.1%`, but **target/direction (`76.6%`)** and **state change (`73.0%`)** lag — `42.5%` of label failures are wrong target/direction and `25.0%` are right verb / wrong object.

---

## 5. Implications for Our Argus + Antigravity Minibench
1. **Drop-in Evaluation Target:** Our 25 extracted `homer_*` episodes (`data/videos/` + `data/annotations/`, `470` gold segments) directly reproduce WGO-Bench's HomER split. The published baseline to beat on this exact 25-episode split is **`0.227` Segment F1**.
2. **Mapping Argus → WGO-Bench:**
   - Argus produces dense timestamped segments with `start`, `end`, and rich `labels` (verb, object, target, per-hand actions, etc.).
   - To score Argus outputs on WGO-Bench, we project each Argus segment to `{start_sec, end_sec, subtask}` (combining verb + object + target/state into a concise self-contained imperative phrase) and run WGO-Bench's exact **Segment F1 (IoU ≥ 0.75, snapped edges)** + **LLM-judge** + **Semantic E2E F1** scorer.
3. **Agentic Testing (e.g., Gemini 4 Hydrogen Low on Antigravity):**
   - We can compare (a) **Argus contact-sheet pipeline** (single-call timestamped sheets, `0.5 s` / 2 fps) vs. (b) **native video input** (`0.5×` slowed `2 fps` MP4 via `read_file`) vs. (c) **Argus dense schema** vs. **WGO-Bench GEPA prompt** (`completed_events_duration_prior_v1`).
   - Because HomER episodes average `94.0 s` (`~188` frames at 2 fps = `~10` `4×5` contact sheets), a single full-episode call fits comfortably in context without triggering split-boundary bias.
