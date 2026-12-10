import json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
OUT_ROOT = REPO_ROOT / "ego_dataset"
OUT_PARQUET = OUT_ROOT / "data" / "annotations.parquet"


def main():
    OUT_PARQUET.parent.mkdir(parents=True, exist_ok=True)
    annot_files = sorted((DATA_DIR / "annotations").glob("*.json"))
    assert len(annot_files) == 25, f"Expected 25 annotations, found {len(annot_files)}"

    segment_struct = pa.struct([
        ("start_sec", pa.float64()),
        ("end_sec", pa.float64()),
        ("subtask", pa.string()),
    ])
    schema = pa.schema([
        ("id", pa.string()),
        ("video", pa.large_binary()),
        ("instruction", pa.string()),
        ("segments", pa.list_(segment_struct)),
        ("metadata", pa.string()),
    ])

    total_segments = 0
    total_video_bytes = 0
    rows_summary = []

    with pq.ParquetWriter(OUT_PARQUET, schema, compression="NONE") as writer:
        for af in annot_files:
            rec = json.loads(af.read_text(encoding="utf-8"))
            vid_path = DATA_DIR / rec["video_file"]
            vid_bytes = vid_path.read_bytes()
            total_video_bytes += len(vid_bytes)
            segs = rec.get("segments") or []
            total_segments += len(segs)
            meta_str = json.dumps(rec["metadata"]) if rec.get("metadata") is not None else None

            table = pa.table(
                {
                    "id": [rec["id"]],
                    "video": [vid_bytes],
                    "instruction": [rec["instruction"]],
                    "segments": [segs],
                    "metadata": [meta_str],
                },
                schema=schema,
            )
            writer.write_table(table)
            rows_summary.append({
                "id": rec["id"],
                "num_segments": len(segs),
                "video_bytes": len(vid_bytes),
            })

    pq_size = OUT_PARQUET.stat().st_size
    summary = {
        "source": "macrodata/WGO-Bench",
        "subset": "egocentric_720p_480p (homer_*)",
        "num_episodes": len(annot_files),
        "total_segments": total_segments,
        "total_video_bytes": total_video_bytes,
        "parquet_bytes": pq_size,
        "parquet_size_mb": round(pq_size / (1024 * 1024), 2),
        "episodes": rows_summary,
    }
    (OUT_ROOT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    readme = f"""---
pretty_name: WGO-Bench Egocentric (720p/480p)
license: cc-by-nc-sa-4.0
configs:
- config_name: default
  data_files:
  - split: train
    path: data/annotations.parquet
---

# WGO-Bench Egocentric Subset (720p / 480p)

Extracted egocentric (`homer_*`) subset of [`macrodata/WGO-Bench`](https://huggingface.co/datasets/macrodata/WGO-Bench) with all >720p videos downscaled to `1280×720` (`libx264`, CRF 23, `yuv420p`) and all ≤720p videos kept intact.

- **Episodes:** {len(annot_files)} (`homer_*`)
- **Gold subtask segments:** {total_segments}
- **Parquet size:** {pq_size / (1024*1024):.2f} MB (`{pq_size:,}` bytes)
- **Columns:** `id`, `video` (MP4 bytes), `instruction`, `segments`, `metadata`

## Quick Start

```python
import pyarrow.parquet as pq
table = pq.read_table("data/annotations.parquet")
print(table.num_rows, table.column_names)
```
"""
    (OUT_ROOT / "README.md").write_text(readme, encoding="utf-8")

    print(f"Built {OUT_PARQUET}")
    print(f"Episodes: {len(annot_files)}, Segments: {total_segments}")
    print(f"Parquet size: {pq_size / (1024*1024):.2f} MB ({pq_size:,} bytes)")


if __name__ == "__main__":
    main()
