"""Versioned calibration/test/stress protocols for classical inspection methods."""

from dataclasses import asdict
from pathlib import Path
import csv
import platform
from time import perf_counter

import numpy as np
import scipy
import PIL
from PIL import Image

from .detector import METHODS, Settings, anomaly_score, quality_reason, threshold_mask, inspect_frame
from .metrics import pixel_counts, summarize
from .reporting import write_json, save_gallery, write_html
from .simulator import VERSION, SEED, STRESS, samples, scenario_set

THRESHOLDS = (12, 16, 20, 24, 28)
AREAS = (6, 12)
ROBUST_THRESHOLDS = (6, 8, 10, 12, 16, 20, 24, 28)
ROBUST_AREAS = (6, 12, 24)
CALIBRATION_PER_SCENARIO = 8
TEST_PER_SCENARIO = 12
STRESS_PER_SCENARIO = 8


def _row(sample, method, status, mask, regions=0):
    return {
        "sample_id": sample.sample_id,
        "split": sample.split,
        "scenario": sample.scenario,
        "method": method,
        "has_defect": bool(sample.truth.any()),
        "status": status,
        "region_count": regions,
        **pixel_counts(sample.truth, mask),
    }


def calibrate(calibration, method, *, protocol="v1"):
    """Choose from the declared grid using the protocol's calibration split only."""
    if protocol not in ("v1", "v2"):
        raise ValueError("unknown protocol")
    expected = "calibration-v2" if protocol == "v2" else "calibration"
    if not calibration or any(s.split != expected for s in calibration):
        raise ValueError("calibration accepts the declared calibration split only")
    thresholds = ROBUST_THRESHOLDS if protocol == "v2" else THRESHOLDS
    areas = ROBUST_AREAS if protocol == "v2" else AREAS
    prepared = [(s, anomaly_score(s.image, method), quality_reason(s.image)) for s in calibration]
    candidates = []
    for threshold in thresholds:
        for area in areas:
            settings = Settings(method, threshold, area)
            rows = []
            for s, score, reason in prepared:
                mask = np.zeros(s.image.shape, dtype=bool) if reason else threshold_mask(score, settings)
                status = "uninspectable" if reason else ("review_required" if mask.any() else "no_anomaly_flagged")
                rows.append(_row(s, method, status, mask))
            m = summarize(rows)
            objective = .6 * (m["pixel_f1"] or 0) + .4 * (m["frame_balanced_accuracy"] or 0)
            candidates.append({"settings": asdict(settings), "objective": objective, "metrics": m})
    # Deterministic tie-break: stricter threshold, then larger component size.
    best = max(candidates, key=lambda c: (c["objective"], c["settings"]["threshold"],
                                         c["settings"]["min_area"]))
    return {"selected": best["settings"], "objective": best["objective"], "candidates": candidates}


def evaluate(dataset, settings):
    rows, durations, gallery = [], [], []
    for sample in dataset:
        start = perf_counter()
        record, mask, _ = inspect_frame(sample.image, settings)
        durations.append((perf_counter() - start) * 1000)
        rows.append(_row(sample, settings.method, record["status"], mask, len(record["regions"])))
        if sample.sample_id.endswith("-0000"):
            gallery.append((sample, record, mask))
    return rows, durations, gallery


def _group(rows):
    return {
        "overall": summarize(rows),
        "by_scenario": {s: summarize([r for r in rows if r["scenario"] == s])
                        for s in sorted({r["scenario"] for r in rows})},
    }


def run(output: Path, protocol="v1") -> dict:
    if protocol not in ("v1", "v2"):
        raise ValueError("unknown protocol")
    suffix = "-v2" if protocol == "v2" else ""
    methods = METHODS if protocol == "v2" else ("global", "local")
    gallery_method = "detrended" if protocol == "v2" else "local"
    calibration = samples("calibration" + suffix, CALIBRATION_PER_SCENARIO)
    test = samples("test" + suffix, TEST_PER_SCENARIO)
    stress = samples("stress" + suffix, STRESS_PER_SCENARIO)
    ids = [s.sample_id for s in calibration + test + stress]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate simulator sample identity")
    report = {
        "protocol": "steel-inspection-benchmark-" + protocol,
        "gallery_method": gallery_method,
        "dataset": {"version": VERSION, "seed": SEED, "calibration": len(calibration),
                    "test": len(test), "stress": len(stress),
                    "calibration_scenarios": list(scenario_set("calibration" + suffix)),
                    "stress_scenarios": list(STRESS), "split_suffix": suffix},
        "selection_rule": "0.6 pooled pixel F1 + 0.4 frame balanced accuracy; ties prefer larger threshold and area",
        "calibration": {}, "results": {},
        "evidence_scope": "Synthetic simulator only; no real-line accuracy, class recognition or throughput claim.",
    }
    timing = {"environment": {"python": platform.python_version(), "system": platform.platform(),
                               "numpy": np.__version__, "scipy": scipy.__version__, "pillow": PIL.__version__},
              "scope": "Per-frame inspect_frame wall time; includes quality, scoring, components and regions; excludes image I/O, generation and rendering.",
              "methods": {}}
    all_rows = []
    gallery_rows = []
    output.mkdir(parents=True, exist_ok=False)
    for method in methods:
        calibrated = calibrate(calibration, method, protocol=protocol)
        report["calibration"][method] = calibrated
        settings = Settings(**calibrated["selected"])
        write_json(output / f"selected-{method}.json", asdict(settings))
        report["results"][method] = {}
        timing["methods"][method] = {}
        for split, dataset in (("test", test), ("stress", stress)):
            rows, durations, gallery = evaluate(dataset, settings)
            all_rows.extend(rows)
            report["results"][method][split] = _group(rows)
            timing["methods"][method][split] = {
                "frames": len(durations), "median_ms": float(np.median(durations)),
                "p95_ms": float(np.percentile(durations, 95)),
            }
            if method == gallery_method:
                gallery_rows.extend(gallery)
    write_json(output / "report.json", report)
    write_json(output / "timing.json", timing)
    with (output / "frames.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(all_rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(all_rows)
    save_gallery(gallery_rows, output / "gallery.png", gallery_method)
    example = next(s for s in test if s.scenario == "scratch")
    Image.fromarray(example.image).save(output / "example-input.png")
    Image.fromarray(example.truth.astype(np.uint8)*255).save(output / "example-truth.png")
    write_html(report, output / "report.html")
    return report
