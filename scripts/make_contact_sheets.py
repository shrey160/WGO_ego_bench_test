"""Generate Macrodata WGO-Bench style 20-frame (4x5) timestamped contact sheets.

Default recipe from Macrodata Labs blog (best segmentation F1):
- Sampling rate: 0.5s (2 fps)
- Tile width: 224px (aspect-ratio preserved)
- Sheet layout: 4 rows x 5 columns = 20 frames (10.0s per sheet)
- Visual timestamps burned into top-left of each tile (e.g., "12.5s")
"""

import argparse
import json
import math
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
SHEETS_ROOT = REPO_ROOT / "sheets"


def extract_frames_ffmpeg(video_path: Path, out_dir: Path, fps: float, tile_width: int) -> list[Path]:
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(video_path),
        "-vf", f"fps={fps},scale={tile_width}:-2",
        "-q:v", "2",
        str(out_dir / "frame_%05d.jpg"),
    ]
    subprocess.run(cmd, check=True)
    return sorted(out_dir.glob("frame_*.jpg"))


def load_font(size: int):
    candidates = (
        "arialbd.ttf",
        "arial.ttf",
        "DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial.ttf",
    )
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def build_sheets_for_episode(
    episode_id: str,
    fps: float = 2.0,
    tile_width: int = 224,
    cols: int = 5,
    rows: int = 4,
    out_root: Path = SHEETS_ROOT,
) -> dict:
    video_path = DATA_DIR / "videos" / f"{episode_id}.mp4"
    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")

    ep_out = out_root / episode_id
    ep_out.mkdir(parents=True, exist_ok=True)
    # Clean old sheets if re-generating
    for old in ep_out.glob("sheet_*.jpg"):
        old.unlink()

    per_sheet = cols * rows
    step_sec = 1.0 / fps
    font = load_font(max(14, tile_width // 14))

    with tempfile.TemporaryDirectory() as tmp:
        frames = extract_frames_ffmpeg(video_path, Path(tmp), fps=fps, tile_width=tile_width)
        if not frames:
            raise RuntimeError(f"No frames extracted from {video_path}")

        with Image.open(frames[0]) as im0:
            tw, th = im0.size

        num_sheets = math.ceil(len(frames) / per_sheet)
        sheet_paths = []

        for s_idx in range(num_sheets):
            batch = frames[s_idx * per_sheet : (s_idx + 1) * per_sheet]
            used_rows = math.ceil(len(batch) / cols)
            sheet = Image.new("RGB", (cols * tw, used_rows * th), (0, 0, 0))
            draw = ImageDraw.Draw(sheet)

            for i, fpath in enumerate(batch):
                global_idx = s_idx * per_sheet + i
                t_sec = global_idx * step_sec
                r = i // cols
                c = i % cols
                x0 = c * tw
                y0 = r * th

                with Image.open(fpath) as tile:
                    sheet.paste(tile, (x0, y0))

                label = f"{t_sec:.1f}s"
                bbox = draw.textbbox((0, 0), label, font=font)
                lw = bbox[2] - bbox[0]
                lh = bbox[3] - bbox[1]
                pad = 3
                draw.rectangle(
                    [x0 + 2, y0 + 2, x0 + 2 + lw + 2 * pad, y0 + 2 + lh + 2 * pad],
                    fill=(0, 0, 0),
                )
                draw.text((x0 + 2 + pad, y0 + 2 + pad - bbox[1]), label, fill=(255, 255, 255), font=font)

            out_path = ep_out / f"sheet_{s_idx + 1:02d}.jpg"
            sheet.save(out_path, format="JPEG", quality=88)
            sheet_paths.append(out_path.name)

    meta = {
        "episode_id": episode_id,
        "fps": fps,
        "step_sec": step_sec,
        "tile_width": tw,
        "tile_height": th,
        "layout": f"{rows}x{cols}",
        "frames_per_sheet": per_sheet,
        "total_frames": len(frames),
        "duration_covered_sec": round((len(frames) - 1) * step_sec, 2),
        "num_sheets": num_sheets,
        "sheets": sheet_paths,
    }
    (ep_out / "sheets_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


def main():
    parser = argparse.ArgumentParser(description="Build 20-frame timestamped contact sheets for WGO-Bench HomER episodes.")
    parser.add_argument("--episodes", nargs="*", help="Episode IDs (e.g. homer_1 homer_50). Omit for all 25.")
    parser.add_argument("--fps", type=float, default=2.0)
    parser.add_argument("--tile-width", type=int, default=224)
    parser.add_argument("--cols", type=int, default=5)
    parser.add_argument("--rows", type=int, default=4)
    args = parser.parse_args()

    if args.episodes:
        ep_ids = args.episodes
    else:
        ep_ids = sorted(p.stem for p in (DATA_DIR / "videos").glob("*.mp4"))

    for ep_id in ep_ids:
        meta = build_sheets_for_episode(
            ep_id, fps=args.fps, tile_width=args.tile_width, cols=args.cols, rows=args.rows
        )
        print(
            f"{ep_id:10s} | {meta['total_frames']:3d} frames ({meta['duration_covered_sec']:5.1f}s) -> "
            f"{meta['num_sheets']:2d} sheets ({meta['tile_width']}x{meta['tile_height']} tiles)",
            flush=True,
        )


if __name__ == "__main__":
    main()
