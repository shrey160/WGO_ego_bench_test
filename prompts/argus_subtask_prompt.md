# Argus Egocentric Subtask Annotation Prompt (WGO-Bench HomER Minibench)

Use this prompt template for each episode `<episode_id>` (reading all sheets in `sheets/<episode_id>/sheet_*.jpg` in chronological order).

> **Anti-leakage rule:** Do NOT read `data/annotations/` during inference. Only read `sheets/<episode_id>/` and `data/ego_manifest.json` (for the episode's `instruction`).

```text
Run Argus egocentric subtask annotation on `<episode_id>` (<duration_sec>s, <num_sheets> contact sheets).
Episode instruction: "<instruction>"   (omit this line if instruction is empty)
IMPORTANT: Do NOT read `data/annotations/`.

1. Read ALL <num_sheets> contact sheets in chronological order:
   `sheets/<episode_id>/sheet_01.jpg` through `sheet_<NN>.jpg`
   Each sheet is a 4-row x 5-column grid (left-to-right, top-to-bottom), sampled every 0.5s (2 fps), with the exact timestamp burned into the top-left corner of every tile.

2. Produce Argus-format dense egocentric subtask annotations following these boundary rules:
   - Segment only completed human manipulation events (world-state changes): object picked/held, placed/released, moved to a new location, lid/door opened/closed, tool starts/stops affecting a surface, contents poured/transferred.
   - Do NOT split approach, grasp adjustment, small repositioning, hesitation, or retreat unless the world state changes.
   - Do NOT merge distinct pick/place/open/close/pour/wipe events when they complete different states.
   - Labels must be self-contained concise imperative phrases naming the exact manipulated object and target/location.
   - Use the visible tile timestamps for `start` and `end`.

3. Write JSON to `evals/<run_name>/<episode_id>.json` with this exact structure:
{
  "episode_id": "<episode_id>",
  "segments": [
    {
      "start": 0.0,
      "end": 3.5,
      "labels": {
        "subtask": "concise self-contained imperative subtask label",
        "verb": "primary action verb",
        "object": "manipulated object",
        "target": "destination / surface / location or none",
        "hand": "left | right | both"
      }
    }
  ]
}
```
