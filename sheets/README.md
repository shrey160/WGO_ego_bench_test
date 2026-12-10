# `sheets/` — Pre-Rendered 20-Frame Contact Sheets

Contains pre-rendered, visual-timestamped contact sheets for all **25 HomER egocentric episodes** (`43.11 MB` total), following Macrodata Labs' best-performing WGO-Bench input recipe:

- **Sampling rate:** `0.5 s` (`2 fps`)
- **Tile width:** `224px` (aspect ratio preserved)
- **Grid layout:** `4 rows × 5 columns` = `20` frames (`10.0 s` per sheet), reading left-to-right, top-to-bottom
- **Visual timestamps:** Burned into the top-left corner of every tile (`0.0s`, `0.5s`, …)

## Structure

```text
sheets/
└── homer_<id>/
    ├── sheet_01.jpg
    ├── sheet_02.jpg
    ├── ...
    └── sheets_meta.json   # frame count, duration, tile dimensions, sheet list
```

To regenerate sheets at a different resolution or FPS (requires `data/videos/` and `ffmpeg`):
```bash
uv run python scripts/make_contact_sheets.py --tile-width 320 --fps 2.0
```
