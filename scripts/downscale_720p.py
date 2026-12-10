import json
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
VIDEOS_DIR = REPO_ROOT / "data" / "videos"
MANIFEST_PATH = REPO_ROOT / "data" / "ego_manifest.json"


def probe_dims(path: Path) -> tuple[int, int]:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height",
            "-of", "csv=p=0",
            str(path),
        ],
        text=True,
    ).strip()
    w, h = out.split(",")
    return int(w), int(h)


def main():
    before_total = 0
    after_total = 0
    converted = []

    for mp4 in sorted(VIDEOS_DIR.glob("*.mp4")):
        orig_bytes = mp4.stat().st_size
        before_total += orig_bytes
        w, h = probe_dims(mp4)

        if max(w, h) <= 1280 and min(w, h) <= 720:
            after_total += orig_bytes
            continue

        tmp_out = mp4.with_suffix(".720p.tmp.mp4")
        # Scale so height=720 for landscape (or width=720 for portrait), preserving aspect ratio & even dims
        scale_filter = "scale=-2:720" if w >= h else "scale=720:-2"
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(mp4),
            "-vf", scale_filter,
            "-c:v", "libx264", "-crf", "23", "-preset", "fast",
            "-pix_fmt", "yuv420p",
            "-c:a", "copy",
            "-movflags", "+faststart",
            str(tmp_out),
        ]
        subprocess.run(cmd, check=True)
        new_bytes = tmp_out.stat().st_size
        new_w, new_h = probe_dims(tmp_out)
        tmp_out.replace(mp4)
        after_total += new_bytes
        converted.append((mp4.name, f"{w}x{h}", f"{new_w}x{new_h}", orig_bytes, new_bytes))
        print(
            f"{mp4.name:14s} {w}x{h} -> {new_w}x{new_h} | "
            f"{orig_bytes/1048576:6.2f} MB -> {new_bytes/1048576:6.2f} MB "
            f"({(1 - new_bytes/orig_bytes)*100:4.1f}% smaller)",
            flush=True,
        )

    # Update ego_manifest.json with new byte sizes
    if MANIFEST_PATH.exists():
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        total_b = 0
        for ep in manifest["episodes"]:
            p = VIDEOS_DIR.parent / ep["video_file"]
            if p.exists():
                b = p.stat().st_size
                ep["video_bytes"] = b
                ep["video_size_mb"] = round(b / (1024 * 1024), 2)
                total_b += b
        manifest["total_video_bytes"] = total_b
        manifest["total_video_size_human"] = f"{total_b / (1024*1024):.2f} MB"
        MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print("\n=== Downscale Summary ===")
    print(f"Converted files: {len(converted)}")
    print(f"Total before:    {before_total / 1048576:.2f} MB")
    print(f"Total after:     {after_total / 1048576:.2f} MB")
    print(f"Saved:           {(before_total - after_total) / 1048576:.2f} MB ({(1 - after_total/before_total)*100:.1f}%)")


if __name__ == "__main__":
    main()
