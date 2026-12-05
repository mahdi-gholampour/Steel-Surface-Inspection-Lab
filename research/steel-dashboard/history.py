"""Small, transparent per-run inspection journal. Not industrial fault-tolerant storage."""
from __future__ import annotations
from datetime import datetime, timezone
import json
from pathlib import Path
from uuid import uuid4
from detection_core import Inspection, DEFAULT_RESULTS_DIR, REPLAY_SHUFFLE_SEED


def begin_run(*, source_label: str, model_name: str, weights_sha: str,
              out_root: Path = DEFAULT_RESULTS_DIR) -> Path:
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid4().hex[:8]
    folder = out_root / "runs" / run_id
    folder.mkdir(parents=True, exist_ok=False)
    config = {"run_id": run_id, "source_mode": "folder_replay", "source_label": source_label,
              "model_name": model_name, "weights_sha256": weights_sha,
              "started_utc": datetime.now(timezone.utc).isoformat(),
              "camera_connected": False, "plc_connected": False, "industrial_alarm_enabled": False}
    (folder / "run.json").write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    return folder


def record_replay_plan(run_folder: str | Path, images: list[Path], *, seed: int = REPLAY_SHUFFLE_SEED) -> None:
    """Store ordered file names for an auditable, repeatable demo playback."""
    folder = Path(run_folder)
    if not (folder / "run.json").is_file():
        raise ValueError("Invalid run directory")
    plan = {"order": "seeded_shuffle_before_limit", "seed": seed,
            "selected_frames": len(images), "file_names": [p.name for p in images]}
    (folder / "replay_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")


def append_frame(run_folder: str | Path, seq: int, result: Inspection) -> None:
    folder = Path(run_folder)
    if not folder.is_dir() or not (folder / "run.json").is_file():
        raise ValueError("Invalid run directory")
    event = {"seq": seq, **result.to_dict()}
    with (folder / "frames.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")


def append_error(run_folder: str | Path, seq: int, image_name: str, error: str) -> None:
    folder = Path(run_folder)
    with (folder / "errors.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"seq": seq, "image": image_name, "error": error,
                            "timestamp_utc": datetime.now(timezone.utc).isoformat()}, ensure_ascii=False) + "\n")
