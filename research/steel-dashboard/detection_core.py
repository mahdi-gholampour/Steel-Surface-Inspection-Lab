"""Real-inference engine for folder replay.

This module does NOT generate example detections or synthetic performance data.
Actual predictions require the user's trained YOLO26 best.pt checkpoints.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import io
import json
import math
import random
import statistics
import time
from typing import Any

from PIL import Image, ImageDraw, ImageFont, ImageOps

EXPECTED_CLASSES = (
    "Inclusions", "Dents", "Oil Spots", "Pits", "Punching", "Linear", "Macular"
)
PERSIAN_CLASSES = {
    "Inclusions": "آخال", "Dents": "فرورفتگی", "Oil Spots": "لکه روغن",
    "Pits": "حفره", "Punching": "پانچینگ", "Linear": "خطی", "Macular": "لکه‌ای"
}
DEFAULT_RESULTS_DIR = Path(__file__).resolve().parent / "outputs"
DEFAULT_WEIGHT_PATHS = {
    "YOLO26s": Path(__file__).resolve().parent.parent / "baseline_yolo26s_v1/weights/best.pt",
}
VALID_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}


@dataclass(frozen=True)
class Detection:
    class_id: int
    class_name: str
    class_fa: str
    confidence: float
    xyxy: tuple[int, int, int, int]

    def to_dict(self) -> dict:
        row = asdict(self)
        row["xyxy"] = list(self.xyxy)
        return row


@dataclass
class Inspection:
    image_name: str
    source_type: str
    model_name: str
    model_sha256: str
    timestamp_utc: str
    width: int
    height: int
    device: str
    imgsz: int
    confidence_threshold: float
    nms_iou_threshold: float
    wall_ms: float
    model_speed_ms: dict
    detections: list[Detection]
    predict_ms: float | None = None  # synchronized predict pipeline; not pure network-forward latency

    def to_dict(self) -> dict:
        out = asdict(self)
        out["detections"] = [d.to_dict() for d in self.detections]
        out["count"] = len(self.detections)
        out["mean_confidence"] = self.mean_confidence
        return out

    @property
    def mean_confidence(self) -> float | None:
        return (sum(d.confidence for d in self.detections) / len(self.detections)) if self.detections else None

    @property
    def counts(self) -> Counter[str]:
        return Counter(d.class_name for d in self.detections)


def ensure_local_weights(path: str | Path) -> Path:
    p = Path(path).expanduser().resolve()
    if not p.is_file():
        raise FileNotFoundError(f"فایل وزن‌های آموزش‌دیده پیدا نشد: {p}")
    if p.suffix.lower() != ".pt":
        raise ValueError("انتظار فایل best.pt از نوع .pt داریم")
    return p


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()








def clean_input_image(image: Image.Image) -> Image.Image:
    return ImageOps.exif_transpose(image).convert("RGB")










def annotate_image(image: Image.Image, detections: list[Detection]) -> Image.Image:
    rgb = clean_input_image(image)
    draw = ImageDraw.Draw(rgb)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 15)
    except OSError:
        font = ImageFont.load_default()
    for det in detections:
        x1, y1, x2, y2 = det.xyxy
        draw.rectangle((x1, y1, x2, y2), outline=(222, 36, 36), width=max(2, rgb.width // 240))
        label = f"{det.class_name} {det.confidence:.2f}"
        box = draw.textbbox((0, 0), label, font=font)
        tw, th = box[2] - box[0] + 10, box[3] - box[1] + 8
        y_text = max(0, y1 - th)
        x_text = max(0, min(x1, rgb.width - tw))
        draw.rectangle((x_text, y_text, x_text + tw, y_text + th), fill=(222, 36, 36))
        draw.text((x_text + 5, y_text + 4), label, font=font, fill="white")
    return rgb


def image_png_bytes(image: Image.Image) -> bytes:
    output = io.BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def inspection_json_bytes(inspect: Inspection) -> bytes:
    return json.dumps(inspect.to_dict(), ensure_ascii=False, indent=2).encode("utf-8")


def detections_csv_bytes(inspect: Inspection) -> bytes:
    import csv
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["image", "model", "class_id", "class_name", "confidence", "x1", "y1", "x2", "y2"])
    for det in inspect.detections:
        writer.writerow([inspect.image_name, inspect.model_name, det.class_id,
                         det.class_name, f"{det.confidence:.6f}", *det.xyxy])
    return output.getvalue().encode("utf-8-sig")


REPLAY_SHUFFLE_SEED = 42


def list_replay_images(folder: str | Path, *, limit: int = 200,
                       seed: int = REPLAY_SHUFFLE_SEED) -> list[Path]:
    """Mix all images deterministically BEFORE limiting the playback length.

    This never reads annotations, guesses class from names, or uses model outputs to
    reorder data. All supported image files are candidates for every run.
    Same folder contents and seed => same frame order across models and runs.
    """
    p = Path(folder).expanduser().resolve()
    # Keep the evaluation TEST split reserved.
    if "test" in {part.lower() for part in p.parts}:
        raise ValueError("مجموعه آزمون را برای بازپخش انتخاب نکنید؛ از مجموعه اعتبارسنجی یا تصاویر مستقل استفاده کنید")
    if not p.is_dir():
        raise FileNotFoundError(f"پوشه‌ی تصاویر پیدا نشد: {p}")
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("تعداد فریم باید مثبت باشد")
    matches = sorted((f for f in p.iterdir()
                      if f.is_file() and f.suffix.lower() in VALID_IMAGE_EXTENSIONS),
                     key=lambda f: f.name)
    if not matches:
        raise ValueError("پوشه هیچ تصویر پشتیبانی‌شده‌ای ندارد")
    # Never shuffle a pre-truncated sorted subset (old behavior caused missing classes).
    rng = random.Random(seed)
    rng.shuffle(matches)
    return matches[:limit]


def replay_stats(frames: list[Inspection]) -> dict:
    times = [r.wall_ms for r in frames]
    detections = [d for r in frames for d in r.detections]
    return {
        "frames_processed": len(frames),
        "frames_with_detection": sum(bool(r.detections) for r in frames),
        "detections": len(detections),
        "detection_frame_fraction": (sum(bool(r.detections) for r in frames) / len(frames)) if frames else None,
        "median_wall_ms": round(statistics.median(times), 3) if times else None,
        "class_counts": dict(Counter(d.class_name for d in detections)),
    }
