"""Classical anomaly-localization baseline, independent of production research."""

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
from scipy import ndimage

METHODS = ("global", "local", "detrended")
MAX_PIXELS = 1_048_576


@dataclass(frozen=True)
class Settings:
    method: str = "local"
    threshold: float = 18.0
    min_area: int = 8

    def __post_init__(self):
        if self.method not in METHODS:
            raise ValueError("method must be global, local or detrended")
        if type(self.threshold) not in (int, float) or not 1 <= self.threshold <= 255:
            raise ValueError("threshold must be a finite number in [1,255]")
        if type(self.min_area) is not int or not 1 <= self.min_area <= 10_000:
            raise ValueError("min_area must be an integer in [1,10000]")


def validate_frame(frame: np.ndarray) -> None:
    if not isinstance(frame, np.ndarray) or frame.ndim != 2 or frame.dtype != np.uint8:
        raise ValueError("expected a two-dimensional uint8 grayscale frame")
    if min(frame.shape) < 48 or frame.size > MAX_PIXELS:
        raise ValueError("frame must be at least 48 by 48 and at most 1,048,576 pixels")


def quality_reason(frame: np.ndarray) -> str | None:
    validate_frame(frame)
    saturated = np.count_nonzero((frame <= 2) | (frame >= 253)) / frame.size
    if saturated >= 0.20:
        return "excessive_clipping"
    if float(frame.std()) < 2:
        return "insufficient_variation"
    return None


def anomaly_score(frame: np.ndarray, method: str) -> np.ndarray:
    """Absolute intensity residual; scores are not probabilities."""
    validate_frame(frame)
    f = frame.astype(np.float32)
    if method == "global":
        return np.abs(f - np.median(f))
    if method == "detrended":
        # Robust additive row/column background estimate (two median-polish passes).
        # Removes broad directional texture and illumination without using masks.
        residual = f.copy()
        for _ in range(2):
            residual -= np.median(residual, axis=1, keepdims=True)
            residual -= np.median(residual, axis=0, keepdims=True)
        return np.abs(residual)
    if method != "local":
        raise ValueError("unknown scoring method")
    # Two local reference scales capture narrow and wider contrast deviations.
    small = ndimage.uniform_filter(f, size=17, mode="reflect")
    large = ndimage.uniform_filter(f, size=43, mode="reflect")
    return np.maximum(np.abs(f - small), np.abs(f - large))


def threshold_mask(score: np.ndarray, settings: Settings) -> np.ndarray:
    """Filter 8-connected components smaller than min_area."""
    labels, _ = ndimage.label(score >= settings.threshold, structure=np.ones((3, 3), dtype=bool))
    areas = np.bincount(labels.ravel())
    keep = areas >= settings.min_area
    keep[0] = False
    return keep[labels]


def describe_regions(mask: np.ndarray, score: np.ndarray) -> list[dict[str, Any]]:
    labels, count = ndimage.label(mask, structure=np.ones((3, 3), dtype=bool))
    if not count:
        return []
    areas = np.bincount(labels.ravel())
    peaks = ndimage.maximum(score, labels, index=np.arange(1, count + 1))
    regions = []
    for i, bounds in enumerate(ndimage.find_objects(labels), start=1):
        if bounds is None:
            continue
        yy, xx = bounds
        regions.append({
            "region_id": i,
            "bbox_xyxy": [xx.start, yy.start, xx.stop, yy.stop],
            "area_px": int(areas[i]),
            "peak_residual": round(float(peaks[i - 1]), 3),
        })
    return regions


def inspect_frame(frame: np.ndarray, settings: Settings = Settings()) -> tuple[dict, np.ndarray, np.ndarray]:
    """Return a review record, Boolean prediction mask and residual score map."""
    reason = quality_reason(frame)
    if reason:
        score = np.zeros(frame.shape, dtype=np.float32)
        mask = np.zeros(frame.shape, dtype=bool)
        regions = []
        status = "uninspectable"
    else:
        score = anomaly_score(frame, settings.method)
        mask = threshold_mask(score, settings)
        regions = describe_regions(mask, score)
        status = "review_required" if regions else "no_anomaly_flagged"
    return ({
        "schema_version": 1,
        "shape_hw": list(frame.shape),
        "settings": asdict(settings),
        "status": status,
        "quality_reason": reason,
        "operator_review_required": status != "no_anomaly_flagged",
        "flagged_pixels": int(mask.sum()),
        "regions": regions,
        "evidence_scope": "Contrast anomalies only; no automatic product acceptance or rejection.",
    }, mask, score)
