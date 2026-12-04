"""Generate and benchmark synthetic frames, or inspect a supplied PNG."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, UnidentifiedImageError

from .benchmark import run
from .detector import MAX_PIXELS, Settings, inspect_frame
from .reporting import overlay, write_json

MAX_FILE_BYTES = 8 * 1024 * 1024


def _read_bounded(path, limit):
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("input file exceeds size limit")
    return raw


def load_png(path: Path):
    raw = _read_bounded(path, MAX_FILE_BYTES)
    with Image.open(io.BytesIO(raw), formats=("PNG",)) as im:
        if im.format != "PNG" or im.mode not in ("L", "RGB") or getattr(im, "n_frames", 1) != 1:
            raise ValueError("expected a single 8-bit grayscale or RGB PNG")
        if min(im.size) < 48 or im.width * im.height > MAX_PIXELS:
            raise ValueError("image outside supported dimension bounds")
        frame = np.array(im.convert("L"), dtype=np.uint8)
    return frame, hashlib.sha256(raw).hexdigest()


def read_settings(path: Path | None):
    if path is None:
        return Settings()
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate configuration key")
            result[key] = value
        return result

    data = json.loads(_read_bounded(path, 4096).decode("utf-8"), object_pairs_hook=unique_object)
    if not isinstance(data, dict) or set(data) != {"method", "threshold", "min_area"}:
        raise ValueError("settings require exactly method, threshold and min_area")
    return Settings(**data)


def inspect(image_path: Path, output: Path, config: Path | None = None):
    frame, digest = load_png(image_path)
    settings = read_settings(config)
    record, mask, score = inspect_frame(frame, settings)
    record["image_sha256"] = digest
    output.mkdir(parents=True, exist_ok=False)
    Image.fromarray(mask.astype(np.uint8) * 255).save(output / "mask.png")
    Image.fromarray(np.clip(np.rint(score), 0, 255).astype(np.uint8)).save(output / "residual.png")
    overlay(frame, mask, record["regions"]).save(output / "overlay.png")
    write_json(output / "inspection.json", record)
    return record


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    bench = subs.add_parser("benchmark", help="run the fixed synthetic protocol")
    bench.add_argument("--output", type=Path, required=True, help="new directory")
    bench.add_argument("--protocol", choices=("v1", "v2"), default="v2")
    single = subs.add_parser("inspect", help="analyze one local PNG")
    single.add_argument("image", type=Path)
    single.add_argument("--output", type=Path, required=True, help="new directory")
    single.add_argument("--config", type=Path, help="selected settings JSON")
    args = parser.parse_args(argv)
    try:
        if args.command == "benchmark":
            report = run(args.output, args.protocol)
            result = {"dataset": report["dataset"], "results": {
                m: {s: d["overall"] for s, d in splits.items()}
                for m, splits in report["results"].items()
            }}
        else:
            result = inspect(args.image, args.output, args.config)
    except (OSError, ValueError, UnidentifiedImageError, Image.DecompressionBombError, RecursionError):
        print("Inspection error: invalid input, configuration, or output directory.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
