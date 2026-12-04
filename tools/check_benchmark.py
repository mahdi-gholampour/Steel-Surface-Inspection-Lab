"""CI verifies the generated full benchmark and its machine-readable contract."""

import csv
import json
from pathlib import Path
import sys

from PIL import Image


def main(root: Path):
    report=json.loads((root/"report.json").read_text())
    v2=report["protocol"]=="steel-inspection-benchmark-v2"
    assert report["protocol"] in ("steel-inspection-benchmark-v1","steel-inspection-benchmark-v2")
    methods=("global","local","detrended") if v2 else ("global","local")
    suffix="-v2" if v2 else ""
    row_count=len(methods)*104
    assert report["dataset"]["calibration"] == (80 if v2 else 48)
    assert report["dataset"]["test"] == 72
    assert report["dataset"]["stress"] == 32
    assert set(report["results"])==set(methods)
    with (root/"frames.csv").open(newline="") as stream:
        rows=list(csv.DictReader(stream))
    assert len(rows)==row_count
    assert len({(r["method"],r["sample_id"]) for r in rows})==row_count
    assert not any(r["split"].startswith("calibration") for r in rows)
    for method in methods:
        c=report["calibration"][method]
        assert len(c["candidates"])==(24 if v2 else 10)
        assert c["objective"]==max(x["objective"] for x in c["candidates"])
        assert json.loads((root/f"selected-{method}.json").read_text())==c["selected"]
        for split,n in (("test",72),("stress",32)):
            subset=[r for r in rows if r["method"]==method and r["split"]==split+suffix]
            assert len(subset)==n
            m=report["results"][method][split]["overall"]
            assert m["frames"]==n
            assert m["inspectable_frames"]+m["abstained_frames"]==n
            assert sum(m["frame_"+k] for k in ("tp","fp","fn","tn"))==m["inspectable_frames"]
            valid=[r for r in subset if r["status"]!="uninspectable"]
            for key in ("pixel_tp","pixel_fp","pixel_fn","pixel_tn"):
                assert sum(int(r[key]) for r in valid)==m[key]
            assert sum(m["pixel_"+k] for k in ("tp","fp","fn","tn"))==m["inspectable_frames"]*216*144
        assert report["results"][method]["stress"]["by_scenario"]["blank"]["abstained_frames"]==8
    for name in ("gallery.png","example-input.png","example-truth.png"):
        with Image.open(root/name) as image:
            image.verify()
    assert "Synthetic" in (root/"report.html").read_text()
    assert (root/"timing.json").is_file()
    print(f"Benchmark contract PASS: {row_count} method/frame rows, calibration separation, metrics and images verified.")


if __name__=="__main__":
    main(Path(sys.argv[1]))
