# WGO-Bench HomER Egocentric Minibench Results (All 25 Episodes)

- **Date:** 2026-12-10
- **Split:** All **25 HomER egocentric episodes** (`470` gold segments, `39.2 min` total) from [`macrodata/WGO-Bench`](https://huggingface.co/datasets/macrodata/WGO-Bench)
- **Setup:** Argus dense egocentric schema on Macrodata-style `224px` `4×5` (`20` frames = `10 s`, `0.5 s` / `2 fps`) visual-timestamp contact sheets, one-pass per episode via Antigravity subagents (**Gemini 4 Neon Low**).
- **Outputs:** `c:\Phasor\wgo_bench\evals\argus_full25\` (`homer_*.json`, `matches.json`, `judge_verdicts.json`)

---

## Headline Comparison vs. Macrodata WGO-Bench Blog

| Metric | Argus (Ours, Gemini 4 Neon Low, 25 HomER) | Macrodata Best on HomER (Gemini 3.5 Flash) | Macrodata Best Overall (100-ep WGO-Bench) |
|---|---:|---:|---:|
| **Segment F1 (`IoU ≥ 0.75`, snapped)** | **`0.334`** (`143/470` matched, `387` pred) | `0.227` (`84/470` matched) | `0.306` (GEPA) / `0.302` (E2E) |
| **Label Accuracy (on temporal matches)** | **`95.8%`** (`137/143`, Neon Low judge) | — | `73.7%` (one-pass) / `78.1%` (seeded relabel) |
| **Semantic E2E F1** | **`0.320`** (Prec `0.354`, Rec `0.291`) | — | `0.158` (one-pass) / `0.168` (seeded relabel) |
| **`<2s` Segment Recall** | **`15.7%`** (`24/153`) | — | `7.4%` (`13/176` across WGO-Bench) |

> **Note on Judge:** Macrodata's blog used `gemini-3.5-flash` as the LLM judge; our local judge used the same exact Scale-style rubric on Gemini 4 Neon Low.

---

## Recall by Gold Segment Duration (25 HomER Episodes)

| Duration Bucket | Matched / Gold | Recall |
|---|---:|---:|
| `<2s` | `24 / 153` | `15.7%` |
| `2–5s` | `55 / 183` | `30.1%` |
| `5–10s` | `34 / 88` | `38.6%` |
| `10–20s` | `16 / 28` | `57.1%` |
| `≥20s` | `14 / 18` | `77.8%` |

---

## Per-Episode Breakdown

| Episode | Gold | Pred | TP | Prec | Rec | Seg F1 |
|---|---:|---:|---:|---:|---:|---:|
| `homer_5` | 10 | 11 | 8 | 0.727 | 0.800 | **0.762** |
| `homer_4` | 15 | 13 | 10 | 0.769 | 0.667 | **0.714** |
| `homer_33` | 8 | 10 | 6 | 0.600 | 0.750 | **0.667** |
| `homer_40` | 13 | 13 | 8 | 0.615 | 0.615 | **0.615** |
| `homer_7` | 10 | 11 | 6 | 0.545 | 0.600 | **0.571** |
| `homer_3` | 9 | 9 | 5 | 0.556 | 0.556 | **0.556** |
| `homer_1` | 20 | 22 | 11 | 0.500 | 0.550 | **0.524** |
| `homer_10` | 10 | 8 | 4 | 0.500 | 0.400 | 0.444 |
| `homer_29` | 13 | 10 | 5 | 0.500 | 0.385 | 0.435 |
| `homer_12` | 58 | 54 | 20 | 0.370 | 0.345 | 0.357 |
| `homer_11` | 41 | 39 | 14 | 0.359 | 0.342 | 0.350 |
| `homer_9` | 20 | 18 | 6 | 0.333 | 0.300 | 0.316 |
| `homer_56` | 9 | 5 | 2 | 0.400 | 0.222 | 0.286 |
| `homer_2` | 30 | 31 | 8 | 0.258 | 0.267 | 0.262 |
| `homer_48` | 27 | 13 | 5 | 0.385 | 0.185 | 0.250 |
| `homer_15` | 26 | 24 | 6 | 0.250 | 0.231 | 0.240 |
| `homer_39` | 36 | 24 | 7 | 0.292 | 0.194 | 0.233 |
| `homer_50` | 27 | 12 | 4 | 0.333 | 0.148 | 0.205 |
| `homer_41` | 7 | 4 | 1 | 0.250 | 0.143 | 0.182 |
| `homer_52` | 6 | 6 | 1 | 0.167 | 0.167 | 0.167 |
| `homer_38` | 19 | 18 | 3 | 0.167 | 0.158 | 0.162 |
| `homer_37` | 6 | 10 | 1 | 0.100 | 0.167 | 0.125 |
| `homer_60` | 18 | 9 | 1 | 0.111 | 0.056 | 0.074 |
| `homer_59` | 20 | 10 | 1 | 0.100 | 0.050 | 0.067 |
| `homer_53` | 12 | 3 | 0 | 0.000 | 0.000 | 0.000 |
| **MICRO AVG** | **470** | **387** | **143** | **0.370** | **0.304** | **0.334** |

---

## Measured Token Usage & Estimated Direct API Cost (Gemini 4 Neon Low)

Measured from the 3 pilot transcripts (`homer_52`, `homer_40`, `homer_1` — `259.0 s` total, `28` sheets, `41` predicted segments), excluding Antigravity's `~27k` system-prompt overhead:

- **Input tokens:** `33,907` (`~1,211` / 10s sheet) → **`~471,300` tokens / video-hr** (`0.471M`)
- **Output + thinking tokens:** `8,694` (`~212` / segment) → **`~120,800` tokens / video-hr** (`0.121M`)

| Pipeline | Standard API / video-hr | Batch API / video-hr |
|---|---:|---:|
| **Argus One-Pass (Gemini 4 Neon Low, \$3.00 in / \$15.00 out)** | **`~$3.23/hr`** (\$1.41 in + \$1.81 out) | **`~$1.61/hr`** |
| **Argus One-Pass (Gemini 4 Hydrogen Low, \$1.50 in / \$7.50 out)** *(projected)* | `~$1.61/hr` | `~$0.81/hr` |
| Macrodata Best E2E *(Gemini 3.5 Flash, Segment → Seeded Relabel)* | `\$5.27/hr` | `\$2.64/hr` |
| Macrodata Seg-Only *(Gemini 3.5 Flash, one-pass)* | `\$0.86/hr` | `\$0.43/hr` |
