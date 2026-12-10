# `prompts/` — Canonical Benchmark Prompts

Reusable, harness-agnostic prompts for reproducing the 25-episode HomER egocentric minibench on any agent or model:

- [`argus_subtask_prompt.md`](argus_subtask_prompt.md) — One-pass Argus egocentric subtask annotation prompt with WGO-Bench's completed-events boundary rules and JSON output schema (`start`, `end`, `labels: {subtask, verb, object, target, hand}`).
- [`wgo_judge_prompt.md`](wgo_judge_prompt.md) — Exact Scale-style LLM-as-Judge rubric from Macrodata Labs' WGO-Bench blog for grading temporal matches (`IoU >= 0.75`) and computing Semantic E2E F1.
