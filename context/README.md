# Context Directory Index

This folder persists working memory, chronological work logs, and durable technical findings across sessions in `c:\Phasor\wgo_bench`.

## Memory Rules

- **`state.md`** — Read at the start of every session; update in place at the end. **Maximum 150 lines.** Keep only current state, active blockers/tasks, and next steps.
- **`logs.md`** — **Strictly append-only.** Append a new dated entry at the bottom whenever meaningful work completes; never modify or delete earlier entries.
- **`reference/`** — Durable findings, dataset file manifests, schema notes, and evaluation protocols moved out of `state.md` so `state.md` stays compact.

## Index

| File | Role | When to Read / Update |
|---|---|---|
| [`context.md`](context.md) | High-level project context & pointer to memory files | Read at onboarding or session start |
| [`state.md`](state.md) | Live session state, active tasks, and next steps (<= 150 lines) | Read at session start; overwrite in place at session end |
| [`logs.md`](logs.md) | Chronological, append-only log of completed work and sessions | Read if historical timeline is needed; append only at milestones/session end |
| [`reference/hf-readme.md`](reference/hf-readme.md) | Snapshot of `macrodata/WGO-Bench` Hugging Face dataset card (schema, metrics, annotation policy) | Read before writing evaluation or scoring scripts |
| [`reference/hf-tree.json`](reference/hf-tree.json) | Full file list and byte sizes of `macrodata/WGO-Bench` on Hugging Face | Reference for repo layout |
| [`reference/wgo-bench-blog-summary.md`](reference/wgo-bench-blog-summary.md) | Summary of Macrodata's WGO-Bench blog (metrics, HomER baseline `0.227` F1, prompts, failure modes, Argus minibench notes) | Read before designing or running the 25-video HomER minibench |
| [`reference/macrodata-blog-raw.txt`](reference/macrodata-blog-raw.txt) | Full extracted text of the Macrodata WGO-Bench blog post | Consult for exact prompt wording or ablation numbers |
| [`reference/minibench-results.md`](reference/minibench-results.md) | Full 25-episode HomER Argus minibench scorecard (`0.334` Seg F1, `0.320` E2E F1) | Read to compare future model/prompt runs |
