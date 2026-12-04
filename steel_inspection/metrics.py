"""Explicit pixel and frame metrics; undefined denominators remain null."""

import numpy as np


def pixel_counts(truth: np.ndarray, mask: np.ndarray) -> dict[str, int]:
    if truth.dtype != bool or mask.dtype != bool or truth.shape != mask.shape:
        raise ValueError("expected aligned Boolean masks")
    return {
        "pixel_tp": int(np.count_nonzero(truth & mask)),
        "pixel_fp": int(np.count_nonzero(~truth & mask)),
        "pixel_fn": int(np.count_nonzero(truth & ~mask)),
        "pixel_tn": int(np.count_nonzero(~truth & ~mask)),
    }


def _ratio(n, d):
    return n / d if d else None


def summarize(rows: list[dict]) -> dict:
    valid = [r for r in rows if r["status"] != "uninspectable"]
    tp, fp, fn, tn = (
        sum(r[key] for r in valid)
        for key in ("pixel_tp", "pixel_fp", "pixel_fn", "pixel_tn")
    )
    ftp = sum(r["has_defect"] and r["status"] == "review_required" for r in valid)
    ffp = sum(not r["has_defect"] and r["status"] == "review_required" for r in valid)
    ffn = sum(r["has_defect"] and r["status"] == "no_anomaly_flagged" for r in valid)
    ftn = sum(not r["has_defect"] and r["status"] == "no_anomaly_flagged" for r in valid)
    recall, specificity = _ratio(ftp, ftp + ffn), _ratio(ftn, ftn + ffp)
    return {
        "frames": len(rows),
        "inspectable_frames": len(valid),
        "abstained_frames": len(rows) - len(valid),
        "abstained_defective_frames": sum(
            r["has_defect"] for r in rows if r["status"] == "uninspectable"
        ),
        "frame_tp": ftp, "frame_fp": ffp, "frame_fn": ffn, "frame_tn": ftn,
        "frame_recall": recall,
        "frame_specificity": specificity,
        "frame_balanced_accuracy": (recall + specificity) / 2
            if recall is not None and specificity is not None else None,
        "pixel_tp": tp, "pixel_fp": fp, "pixel_fn": fn, "pixel_tn": tn,
        "pixel_precision": _ratio(tp, tp + fp),
        "pixel_recall": _ratio(tp, tp + fn),
        "pixel_f1": _ratio(2 * tp, 2 * tp + fp + fn),
        "pixel_iou": _ratio(tp, tp + fp + fn),
        "pixel_false_positive_rate": _ratio(fp, fp + tn),
    }
