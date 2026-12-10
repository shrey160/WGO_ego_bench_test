"""Local WGO-Bench Evaluator (HomER Egocentric Minibench).

Implements Macrodata Labs' exact grading protocol:
1. Outer-edge snapping: snap first predicted start_sec and last predicted end_sec
   to the gold episode's first start_sec and last end_sec.
2. Segment F1 (IoU >= 0.75): 1-to-1 greedy max-IoU matching.
3. Duration-bucket recall breakdown: <2s, 2-5s, 5-10s, 10-20s, >=20s.
4. Supports both WGO-Bench JSON (`segments[].{start_sec, end_sec, subtask}`)
   and Argus JSON (`segments[].{start, end, labels}`).
5. Optional LLM-judge results (`--judge-file`) to compute Label Accuracy on
   temporal matches and Semantic E2E F1.
"""

import argparse
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ANNOT_DIR = REPO_ROOT / "data" / "annotations"


def argus_labels_to_subtask(labels: dict) -> str:
    """Project Argus dense `labels` dict to a concise self-contained subtask string."""
    if not isinstance(labels, dict):
        return str(labels or "").strip()
    for key in ("subtask", "action_description", "description", "summary", "action"):
        val = labels.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    # Fallback: combine verb + object + target/location if present
    parts = []
    for k in ("verb", "action_verb", "manipulated_object", "object", "target", "destination", "location"):
        v = labels.get(k)
        if isinstance(v, str) and v.strip() and v.strip().lower() not in ("none", "n/a", "null"):
            parts.append(v.strip())
    if parts:
        return " ".join(parts)
    # Last resort: join non-empty string values
    vals = [str(v).strip() for v in labels.values() if isinstance(v, str) and v.strip()]
    return "; ".join(vals[:3])


def load_predictions(pred_path: Path) -> list[dict]:
    data = json.loads(pred_path.read_text(encoding="utf-8"))
    raw_segs = data["segments"] if isinstance(data, dict) and "segments" in data else data
    out = []
    for s in raw_segs:
        start = float(s.get("start_sec", s.get("start", 0.0)))
        end = float(s.get("end_sec", s.get("end", start)))
        if "subtask" in s and isinstance(s["subtask"], str):
            subtask = s["subtask"].strip()
        elif "label" in s and isinstance(s["label"], str):
            subtask = s["label"].strip()
        elif "labels" in s:
            subtask = argus_labels_to_subtask(s["labels"])
        else:
            subtask = ""
        if end > start:
            out.append({"start_sec": start, "end_sec": end, "subtask": subtask})
    out.sort(key=lambda x: (x["start_sec"], x["end_sec"]))
    return out


def compute_iou(a_start: float, a_end: float, b_start: float, b_end: float) -> float:
    inter = max(0.0, min(a_end, b_end) - max(a_start, b_start))
    if inter <= 0.0:
        return 0.0
    union = max(a_end, b_end) - min(a_start, b_start)
    return inter / union if union > 0.0 else 0.0


def duration_bucket(dur: float) -> str:
    if dur < 2.0:
        return "<2s"
    if dur < 5.0:
        return "2-5s"
    if dur < 10.0:
        return "5-10s"
    if dur < 20.0:
        return "10-20s"
    return ">=20s"


def evaluate_episode(
    episode_id: str,
    pred_segs: list[dict],
    iou_thresh: float = 0.75,
    snap_edges: bool = True,
) -> dict:
    gold_path = ANNOT_DIR / f"{episode_id}.json"
    gold_data = json.loads(gold_path.read_text(encoding="utf-8"))
    gold_segs = sorted(gold_data["segments"], key=lambda x: (x["start_sec"], x["end_sec"]))
    instruction = gold_data.get("instruction", "")

    preds = [dict(p) for p in pred_segs]
    if snap_edges and preds and gold_segs:
        preds[0]["start_sec"] = gold_segs[0]["start_sec"]
        preds[-1]["end_sec"] = gold_segs[-1]["end_sec"]

    # Build all candidate pairs above threshold and match 1-to-1 by descending IoU
    candidates = []
    for gi, g in enumerate(gold_segs):
        for pi, p in enumerate(preds):
            iou = compute_iou(g["start_sec"], g["end_sec"], p["start_sec"], p["end_sec"])
            if iou >= iou_thresh:
                candidates.append((iou, gi, pi))
    candidates.sort(key=lambda x: -x[0])

    matched_g = set()
    matched_p = set()
    matches = []
    for iou, gi, pi in candidates:
        if gi in matched_g or pi in matched_p:
            continue
        matched_g.add(gi)
        matched_p.add(pi)
        matches.append({
            "episode_id": episode_id,
            "instruction": instruction,
            "gold_idx": gi,
            "pred_idx": pi,
            "iou": round(iou, 4),
            "gold_start": gold_segs[gi]["start_sec"],
            "gold_end": gold_segs[gi]["end_sec"],
            "pred_start": preds[pi]["start_sec"],
            "pred_end": preds[pi]["end_sec"],
            "gt_label": gold_segs[gi]["subtask"],
            "pred_label": preds[pi]["subtask"],
        })

    tp = len(matches)
    fp = len(preds) - tp
    fn = len(gold_segs) - tp
    prec = tp / len(preds) if preds else 0.0
    rec = tp / len(gold_segs) if gold_segs else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0

    buckets = {k: [0, 0] for k in ("<2s", "2-5s", "5-10s", "10-20s", ">=20s")}
    for gi, g in enumerate(gold_segs):
        b = duration_bucket(g["end_sec"] - g["start_sec"])
        buckets[b][1] += 1
        if gi in matched_g:
            buckets[b][0] += 1

    return {
        "episode_id": episode_id,
        "gold_count": len(gold_segs),
        "pred_count": len(preds),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "segment_f1": round(f1, 4),
        "buckets": buckets,
        "matches": matches,
    }


def main():
    parser = argparse.ArgumentParser(description="Evaluate predictions against WGO-Bench HomER gold annotations.")
    parser.add_argument("pred_dir", type=Path, help="Directory containing <episode_id>.json prediction files.")
    parser.add_argument("--iou", type=float, default=0.75)
    parser.add_argument("--no-snap", action="store_true")
    parser.add_argument("--export-matches", type=Path, help="Optional path to export temporal matches for LLM judge.")
    parser.add_argument("--judge-file", type=Path, help="Optional JSON file with judge verdicts [{episode_id, gold_idx, match}].")
    args = parser.parse_args()

    pred_files = sorted(args.pred_dir.glob("homer_*.json"))
    if not pred_files:
        raise SystemExit(f"No homer_*.json files found in {args.pred_dir}")

    tot_tp = tot_pred = tot_gold = 0
    agg_buckets = {k: [0, 0] for k in ("<2s", "2-5s", "5-10s", "10-20s", ">=20s")}
    all_matches = []

    print(f"{'Episode':10s} | {'Gold':>4s} | {'Pred':>4s} | {'TP':>3s} | {'Prec':>6s} | {'Rec':>6s} | {'Seg F1':>6s}")
    print("-" * 58)
    for pf in pred_files:
        ep_id = pf.stem
        preds = load_predictions(pf)
        res = evaluate_episode(ep_id, preds, iou_thresh=args.iou, snap_edges=not args.no_snap)
        tot_tp += res["tp"]
        tot_pred += res["pred_count"]
        tot_gold += res["gold_count"]
        for k, (m, t) in res["buckets"].items():
            agg_buckets[k][0] += m
            agg_buckets[k][1] += t
        all_matches.extend(res["matches"])
        print(
            f"{ep_id:10s} | {res['gold_count']:4d} | {res['pred_count']:4d} | "
            f"{res['tp']:3d} | {res['precision']:6.3f} | {res['recall']:6.3f} | {res['segment_f1']:6.3f}"
        )

    prec = tot_tp / tot_pred if tot_pred else 0.0
    rec = tot_tp / tot_gold if tot_gold else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    print("-" * 58)
    print(f"{'MICRO AVG':10s} | {tot_gold:4d} | {tot_pred:4d} | {tot_tp:3d} | {prec:6.3f} | {rec:6.3f} | {f1:6.3f}")

    print("\nRecall by gold segment duration:")
    for k, (m, t) in agg_buckets.items():
        pct = (m / t * 100.0) if t else 0.0
        print(f"  {k:6s}: {m:3d}/{t:3d} ({pct:5.1f}%)")

    if args.export_matches:
        args.export_matches.parent.mkdir(parents=True, exist_ok=True)
        args.export_matches.write_text(json.dumps(all_matches, indent=2), encoding="utf-8")
        print(f"\nExported {len(all_matches)} temporal matches to {args.export_matches}")

    if args.judge_file and args.judge_file.exists():
        verdicts = json.loads(args.judge_file.read_text(encoding="utf-8"))
        vmap = {(v["episode_id"], v["gold_idx"]): bool(v["match"]) for v in verdicts}
        sem_tp = sum(1 for m in all_matches if vmap.get((m["episode_id"], m["gold_idx"]), False))
        lbl_acc = sem_tp / len(all_matches) if all_matches else 0.0
        s_prec = sem_tp / tot_pred if tot_pred else 0.0
        s_rec = sem_tp / tot_gold if tot_gold else 0.0
        s_f1 = (2 * s_prec * s_rec / (s_prec + s_rec)) if (s_prec + s_rec) > 0 else 0.0
        print(f"\n=== Semantic E2E (with LLM Judge) ===")
        print(f"Label accuracy on temporal matches: {sem_tp}/{len(all_matches)} ({lbl_acc*100:.1f}%)")
        print(f"Semantic Precision: {s_prec:.3f} | Recall: {s_rec:.3f} | Semantic E2E F1: {s_f1:.3f}")


if __name__ == "__main__":
    main()
