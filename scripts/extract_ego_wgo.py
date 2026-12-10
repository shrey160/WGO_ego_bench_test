import json
import os
from collections import Counter
from pathlib import Path

from huggingface_hub import HfFileSystem
import pyarrow.parquet as pq

PARQUET_PATH = "datasets/macrodata/WGO-Bench/data/annotations.parquet"
REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "data"
VIDEOS_DIR = OUT_DIR / "videos"
ANNOT_DIR = OUT_DIR / "annotations"


def fmt_bytes(n: int) -> str:
    v = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if v < 1024.0:
            return f"{v:.2f} {unit}"
        v /= 1024.0
    return f"{v:.2f} TB"


def is_ego(ep_id: str, meta_str: str) -> bool:
    if ep_id.lower().startswith("homer"):
        return True
    if meta_str:
        try:
            m = json.loads(meta_str)
            src = str(m.get("source", "") or m.get("dataset", "")).lower()
            if "homer" in src or "ego" in src:
                return True
        except Exception:
            pass
    return False


def main():
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    ANNOT_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Opening remote Parquet via HfFileSystem: {PARQUET_PATH}", flush=True)
    fs = HfFileSystem()
    with fs.open(PARQUET_PATH, "rb") as f:
        pf = pq.ParquetFile(f)
        meta = pf.metadata
        print(f"Total rows: {meta.num_rows}, Row groups: {meta.num_row_groups}")
        print(f"Columns: {pf.schema_arrow.names}")

        # Inspect non-video columns across all row groups
        prefix_counts = Counter()
        ego_row_groups = []
        all_rows_meta = []

        for rg_idx in range(meta.num_row_groups):
            rg_table = pf.read_row_group(rg_idx, columns=["id", "instruction", "segments", "metadata"])
            rg_py = rg_table.to_pylist()
            rg_has_ego = False
            for row in rg_py:
                ep_id = row["id"]
                prefix = ep_id.split("_")[0] if "_" in ep_id else ep_id
                prefix_counts[prefix] += 1
                ego = is_ego(ep_id, row.get("metadata") or "")
                if ego:
                    rg_has_ego = True
                all_rows_meta.append((rg_idx, ep_id, ego, len(row.get("segments") or [])))
            if rg_has_ego:
                ego_row_groups.append(rg_idx)

        print("\nEpisode counts by ID prefix:")
        for k, v in sorted(prefix_counts.items()):
            print(f"  {k}: {v}")

        ego_meta = [r for r in all_rows_meta if r[2]]
        print(f"\nEgocentric episodes found: {len(ego_meta)}")
        print(f"Egocentric total segments: {sum(r[3] for r in ego_meta)}")
        print(f"Row groups containing egocentric rows: {ego_row_groups} (out of {meta.num_row_groups})")

        # Read only the row groups that contain egocentric episodes
        manifest = []
        total_video_bytes = 0
        for rg_idx in ego_row_groups:
            print(f"Reading row group {rg_idx} (with video bytes)...")
            rg_table = pf.read_row_group(rg_idx, columns=["id", "video", "instruction", "segments", "metadata"])
            for row in rg_table.to_pylist():
                ep_id = row["id"]
                if not is_ego(ep_id, row.get("metadata") or ""):
                    continue
                video_bytes = row["video"]
                if isinstance(video_bytes, dict) and "bytes" in video_bytes:
                    video_bytes = video_bytes["bytes"]
                nbytes = len(video_bytes)
                total_video_bytes += nbytes

                vid_path = VIDEOS_DIR / f"{ep_id}.mp4"
                vid_path.write_bytes(video_bytes)

                meta_parsed = None
                if row.get("metadata"):
                    try:
                        meta_parsed = json.loads(row["metadata"])
                    except Exception:
                        meta_parsed = row["metadata"]

                annot = {
                    "id": ep_id,
                    "instruction": row["instruction"],
                    "segments": row["segments"],
                    "metadata": meta_parsed,
                    "video_file": f"videos/{ep_id}.mp4",
                    "video_bytes": nbytes,
                }
                annot_path = ANNOT_DIR / f"{ep_id}.json"
                annot_path.write_text(json.dumps(annot, indent=2), encoding="utf-8")

                manifest.append({
                    "id": ep_id,
                    "instruction": row["instruction"],
                    "num_segments": len(row["segments"] or []),
                    "video_bytes": nbytes,
                    "video_size_mb": round(nbytes / (1024 * 1024), 2),
                    "video_file": f"videos/{ep_id}.mp4",
                    "annotation_file": f"annotations/{ep_id}.json",
                })

        manifest.sort(key=lambda x: x["id"])
        summary = {
            "source": "macrodata/WGO-Bench",
            "subset": "egocentric (homer_*)",
            "num_episodes": len(manifest),
            "total_segments": sum(m["num_segments"] for m in manifest),
            "total_video_bytes": total_video_bytes,
            "total_video_size_human": fmt_bytes(total_video_bytes),
            "episodes": manifest,
        }
        (OUT_DIR / "ego_manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

        print("\n=== Extraction Complete ===")
        print(f"Egocentric episodes extracted: {len(manifest)}")
        print(f"Total egocentric segments:     {summary['total_segments']}")
        print(f"Total egocentric video size:   {fmt_bytes(total_video_bytes)} ({total_video_bytes:,} bytes)")
        print(f"Saved to: {OUT_DIR}")


if __name__ == "__main__":
    main()
