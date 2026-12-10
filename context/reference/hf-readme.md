---
pretty_name: WGO-Bench
task_categories:
- robotics
- video-classification
- video-text-to-text
language:
- en
tags:
- benchmark
- temporal-segmentation
- action-segmentation
- subtask-annotation
- vlm-evaluation
- robotics
- robot-learning
- egocentric-video
- droid
- robocoin
- galaxea
- homer
license: cc-by-nc-sa-4.0
size_categories:
- n<1K
configs:
- config_name: default
  data_files:
  - split: train
    path: data/annotations.parquet
---

<p align="center">
  <a href="https://macrodata.co?utm_source=huggingface&utm_medium=dataset_card&utm_campaign=wgo-bench&utm_content=logo"><picture><source media="(prefers-color-scheme: dark)" srcset="https://macrodata.co/logo-horizontal-on-dark.svg"><img src="https://macrodata.co/logo-horizontal.svg" alt="Macrodata Labs" width="320"></picture></a>
</p>

# WGO-Bench: What's Going On Benchmark

> Built by [Macrodata Labs](https://macrodata.co?utm_source=huggingface&utm_medium=dataset_card&utm_campaign=wgo-bench&utm_content=top_cta). **Need subtask labels or 3D hands on your own robot or egocentric video? [Send us a sample](https://macrodata.co/contact?utm_source=huggingface&utm_medium=dataset_card&utm_campaign=wgo-bench&utm_content=top_cta).**

WGO-Bench measures how close vision-language models get to human annotators at turning raw robot and egocentric manipulation videos into timestamped subtask labels. It has 100 episodes and 743 hand-annotated subtask segments from three sources: DROID robot arms, a Galaxea R1 Lite humanoid head camera, and HomER egocentric video.

> **Results and method:** [Segmenting Robot Video into Actionable Subtasks](https://macrodata.co/blog/annotating-robot-video-subtasks?utm_source=huggingface&utm_medium=dataset_card&utm_campaign=wgo-bench&utm_content=top_callout) covers how WGO-Bench was built, the 60+ pipeline experiments we ran on it, and the recipe that won.

## Results

Best scores from our write-up, all on the full 100-episode benchmark:

| Task | Metric | Best method | Score |
| --- | --- | --- | ---: |
| Segmentation | Segment F1 (IoU ≥ 0.75) | Gemini 3.5 Flash, contact sheets with visual timestamps, completed-events prompt | **0.306** |
| Labeling (gold boundaries) | LLM-judge accuracy | Gemini 3.5 Flash, previous/current/next segment contact sheets | **61.0%** |
| End-to-end | Segment F1, segment and label both correct | Segment, then seeded relabeling (verify and minimally correct each label) | **0.168** |
| Segmentation baseline | Segment F1 | Fixed 5.77 s windows, no model | 0.070 |

Gemini 3.5 Flash beat the best non-Gemini model (GPT-5.5) by 24.5% on segmentation. The best end-to-end pipeline costs $2.64 per hour of video at batch pricing, roughly 19x less than human annotation. Segmentation is the bottleneck: labels on correctly placed segments are 78.1% accurate, yet end-to-end F1 stays at 0.168.

## Tasks and scoring

- **Segmentation:** predict where one manipulation subtask ends and the next begins. A predicted segment counts as correct when it overlaps a gold segment with IoU ≥ 0.75; we report Segment F1. Before scoring, the first predicted start and last predicted end are snapped to the gold episode edges, since the outer boundaries are ambiguous.
- **Labeling:** given the gold segment boundaries, describe each completed manipulation event. Labels are scored by an LLM judge (`gemini-3.5-flash`) that checks whether the prediction describes the same event as the human label.
- **End-to-end:** both at once. A segment counts only if the boundaries match and the label is judged correct.

## Dataset summary

| Metric | Value |
| --- | ---: |
| Episodes | 100 |
| Gold subtask segments | 743 |
| Mean segment length | 5.77 s |
| Unique task instructions | 63 |
| Format | Parquet, MP4 bytes embedded in each row |
| Robot-state coverage | 75 robotic episodes; HomER is video-only |

| Source | Episodes |
| --- | ---: |
| HomER egocentric videos | 25 |
| RoboInter DROID station-arm videos | 50 |
| RoboCOIN Galaxea R1 Lite head-camera videos | 25 |

## Quick start

```python
from datasets import load_dataset

dataset = load_dataset("macrodata/WGO-Bench", split="train")
example = dataset[0]

print(example["instruction"])
print(example["segments"])  # [{start_sec, end_sec, subtask}, ...]
```

Or read the Parquet directly:

```python
import pandas as pd

df = pd.read_parquet("hf://datasets/macrodata/WGO-Bench/data/annotations.parquet")
```

## Schema

| Column | Type | Description |
| --- | --- | --- |
| `id` | string | Stable episode identifier. |
| `video` | binary | MP4 video bytes embedded directly in the parquet row. |
| `instruction` | string | High-level task instruction for the episode. |
| `segments` | list | Gold `{start_sec, end_sec, subtask}` annotations. |
| `metadata` | string | JSON metadata with source-specific fields. |
| `perception_state` | struct or null | Synchronized, named robot-state channels for DROID/Galaxea; null for HomER. |

DROID keeps EEF position, rotation, and gripper state. Galaxea keeps bilateral arm joints and grippers plus its available EEF- and gripper-derived channels. Actions are not included. HomER has no robot telemetry, so its rows contain `null` rather than synthetic zeros.

## Annotation policy

Segments are atomic, completed manipulation events, not motion fragments. A segment ends when the event is complete (object picked, placed, opened, closed, poured, wiped, cut, transferred), not when the hand returns to a neutral pose. Approach, grasp adjustment and retreat are not separate segments unless the world state changes.

Labels are self-contained: they never refer to earlier actions and name the object and target as precisely as the clip allows ("put the cup on the table next to the bowl", not "put the cup down"). Most robot policies do not see past frames, so labels have to stand on their own.

## Rebuilding robot states

`scripts/perception_sources.lock.json` pins both annotation maps and all 26 upstream robot-dataset revisions. Rebuild the enriched table from the original annotations Parquet:

```bash
python scripts/embed_perception_states.py \
  data/annotations.original.parquet \
  data/annotations.parquet
```

Requires Python 3.11+, `huggingface_hub` and `pyarrow`. The exporter validates episode coverage, frame counts, channel widths and timestamp order, then writes a SHA-256 provenance file next to the enriched Parquet. Pass `--cache-dir` to use a shared Hugging Face cache. The DROID state data comes from one roughly 241 MB upstream tar archive; the embedded state payload adds roughly 1.5 MB.

## Citation

```bibtex
@misc{macrodata2026wgobench,
  title        = {Segmenting Robot Video into Actionable Subtasks},
  author       = {{Macrodata Labs}},
  year         = {2026},
  howpublished = {\url{https://macrodata.co/blog/annotating-robot-video-subtasks}},
  note         = {WGO-Bench: https://huggingface.co/datasets/macrodata/WGO-Bench}
}
```

## About Macrodata Labs

WGO-Bench is built by [Macrodata Labs](https://macrodata.co?utm_source=huggingface&utm_medium=dataset_card&utm_campaign=wgo-bench&utm_content=about). We turn egocentric and robot video into training data for robotics: subtask labels like the ones in this benchmark, plus metric 3D hand tracking and camera pose from our state-of-the-art [MacroHands](https://macrodata.co/blog/macrohands-3d-hands-and-camera-pose-from-egocentric-video?utm_source=huggingface&utm_medium=dataset_card&utm_campaign=wgo-bench&utm_content=about) models ([live demo](https://macrodata.co/demo?utm_source=huggingface&utm_medium=dataset_card&utm_campaign=wgo-bench&utm_content=about)).

- Run the subtask pipeline yourself: [Refiner subtask annotation example](https://macrodata.co/docs/examples/annotations/subtask-annotations?utm_source=huggingface&utm_medium=dataset_card&utm_campaign=wgo-bench&utm_content=about) · [macrodata-labs/refiner](https://github.com/macrodata-labs/refiner)
- Want subtask labels or 3D hands on your own footage? [Send us a sample](https://macrodata.co/contact?utm_source=huggingface&utm_medium=dataset_card&utm_campaign=wgo-bench&utm_content=cta).
