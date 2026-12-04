"""Guard the recorded benchmark settings and metrics, independent of timing."""

import json
from math import isclose
from pathlib import Path
import sys


def compare(actual, reference, context="report"):
    if isinstance(reference, dict):
        assert isinstance(actual, dict) and actual.keys() == reference.keys(), context
        for key in reference:
            compare(actual[key], reference[key], f"{context}.{key}")
    elif isinstance(reference, float):
        assert isinstance(actual, (float, int)) and isclose(
            actual, reference, rel_tol=1e-12, abs_tol=1e-12
        ), context
    else:
        assert actual == reference, context


def main(output: Path, evidence: Path):
    actual = json.loads((output / "report.json").read_text())
    reference = json.loads(evidence.read_text())
    for key, value in reference["dataset"].items():
        compare(actual["dataset"][key], value, f"dataset.{key}")
    calibration = {
        method: {"selected": value["selected"], "objective": value["objective"]}
        for method, value in actual["calibration"].items()
    }
    compare(calibration, reference["calibration"], "calibration")
    compare(actual["results"], reference["results"], "results")
    print(f"Recorded benchmark regression PASS: {actual['protocol']}.")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
