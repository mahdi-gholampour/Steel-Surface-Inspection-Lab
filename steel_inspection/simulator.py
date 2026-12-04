"""Versioned, procedural steel-like texture fixtures and exact synthetic masks.

No real factory images, proprietary data or trained model weights are used.
"""

from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

VERSION = "synthetic-v1"
SEED = 260412
HEIGHT, WIDTH = 144, 216
STANDARD = ("clean", "gradient", "scratch", "pits", "patch", "mixed")
STRESS = ("striped_clean", "low_contrast", "blurred_scratch", "blank")
SPLITS = {"calibration": 1, "test": 2, "stress": 3,
          "calibration-v2": 4, "test-v2": 5, "stress-v2": 6}


def scenario_set(split):
    if split == "calibration-v2":
        return STANDARD + STRESS
    return STRESS if split in ("stress", "stress-v2") else STANDARD


@dataclass(frozen=True)
class Sample:
    sample_id: str
    split: str
    scenario: str
    image: np.ndarray
    truth: np.ndarray


def _mask(rng: np.random.Generator, kind: str) -> np.ndarray:
    canvas = Image.new("L", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(canvas)
    if kind == "scratch":
        x, y = int(rng.integers(16, 86)), int(rng.integers(24, 117))
        dx, dy = int(rng.integers(65, 110)), int(rng.integers(-19, 20))
        draw.line([(x, y), (x + dx // 2, y + dy // 2), (x + dx, y + dy)],
                  fill=255, width=int(rng.integers(2, 5)))
    elif kind == "pits":
        cx, cy = int(rng.integers(45, 170)), int(rng.integers(42, 102))
        for _ in range(int(rng.integers(3, 9))):
            x, y = cx + int(rng.integers(-22, 23)), cy + int(rng.integers(-20, 21))
            r = int(rng.integers(2, 5))
            draw.ellipse((x-r, y-r, x+r, y+r), fill=255)
    elif kind == "patch":
        x, y = int(rng.integers(26, 142)), int(rng.integers(20, 85))
        w, h = int(rng.integers(19, 47)), int(rng.integers(13, 35))
        draw.polygon([(x, y+h//3), (x+w//3, y), (x+w, y+h//5),
                      (x+w-3, y+h), (x+w//4, y+h-2)], fill=255)
    else:
        raise ValueError("unknown procedural defect")
    return np.asarray(canvas) > 0


def make_sample(split: str, scenario: str, index: int) -> Sample:
    if split not in SPLITS:
        raise ValueError("unknown split")
    scenarios = scenario_set(split)
    if scenario not in scenarios or type(index) is not int or not 0 <= index < 10_000:
        raise ValueError("invalid scenario or index")
    rng = np.random.default_rng(np.random.SeedSequence(
        [SEED, SPLITS[split], scenarios.index(scenario), index]
    ))
    yy, xx = np.mgrid[:HEIGHT, :WIDTH]
    level = float(rng.uniform(108, 146))
    rolling = rng.uniform(2, 7) * np.sin(yy / rng.uniform(1.7, 3.8) + rng.uniform(0, 6))
    noise = rng.normal(0, rng.uniform(2, 4), (HEIGHT, WIDTH))
    gradient = rng.uniform(-18, 18) * (xx / (WIDTH - 1) - .5)
    background = level + rolling + gradient + noise
    if scenario == "gradient":
        background += rng.choice([-1, 1]) * 105 * (xx / (WIDTH - 1) - .5)
    if scenario == "striped_clean":
        background += 24 * np.sin(yy / rng.uniform(1.2, 2.4) + rng.uniform(0, 6))
    truth = np.zeros((HEIGHT, WIDTH), dtype=bool)
    if scenario == "blank":
        background = np.full((HEIGHT, WIDTH), rng.choice([0, 128, 255]), dtype=float)
    else:
        kinds = {
            "scratch": ["scratch"], "pits": ["pits"], "patch": ["patch"],
            "mixed": ["scratch", "pits", "patch"], "low_contrast": ["patch"],
            "blurred_scratch": ["scratch"],
        }.get(scenario, [])
        for kind in kinds:
            mask = _mask(rng, kind)
            amplitude = float(rng.uniform(10, 17) if scenario == "low_contrast" else rng.uniform(28, 62))
            sign = rng.choice([-1, 1])
            background += sign * amplitude * mask
            truth |= mask
        if scenario == "blurred_scratch":
            background = ndimage.gaussian_filter(background, sigma=2.2)
            # Ground truth remains the pre-blur defect footprint.
    frame = np.clip(np.rint(background), 0, 255).astype(np.uint8)
    return Sample(f"{split}-{scenario}-{index:04}", split, scenario, frame, truth)


def samples(split: str, per_scenario: int) -> list[Sample]:
    if split not in SPLITS or type(per_scenario) is not int or not 1 <= per_scenario <= 100:
        raise ValueError("invalid split or sample count")
    scenarios = scenario_set(split)
    return [make_sample(split, s, i) for s in scenarios for i in range(per_scenario)]
