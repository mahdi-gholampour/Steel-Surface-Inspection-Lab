"""Produce real generated images and a static, local HTML report."""

from html import escape
from pathlib import Path
import json

import numpy as np
from PIL import Image, ImageDraw


def write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def overlay(frame: np.ndarray, mask: np.ndarray, regions: list[dict]) -> Image.Image:
    rgb = np.repeat(frame[..., None], 3, axis=2)
    rgb[mask] = ((rgb[mask].astype(np.float32) * .35) + np.array([255, 75, 38]) * .65).astype(np.uint8)
    result = Image.fromarray(rgb)
    draw = ImageDraw.Draw(result)
    for region in regions:
        x1, y1, x2, y2 = region["bbox_xyxy"]
        draw.rectangle((x1, y1, x2-1, y2-1), outline="#38d8fa", width=1)
    return result


def error_map(truth: np.ndarray, mask: np.ndarray) -> Image.Image:
    rgb = np.full((*truth.shape, 3), 27, dtype=np.uint8)
    rgb[truth & mask] = (65, 195, 141)
    rgb[~truth & mask] = (247, 158, 69)
    rgb[truth & ~mask] = (230, 83, 106)
    return Image.fromarray(rgb)


def save_gallery(rows: list[tuple], path: Path, method: str = "local") -> None:
    """Every thumbnail is produced from actual simulator and detector output."""
    w, h, gap, left = 108, 72, 8, 110
    width = left + 4*(w+gap) + 10
    height = 68 + len(rows)*(h+gap) + 38
    image = Image.new("RGB", (width, height), "#142638")
    d = ImageDraw.Draw(image)
    d.text((12, 12), "STEEL SURFACE INSPECTION / SYNTHETIC BENCHMARK", fill="#eaf4f8")
    d.text((12, 28), f"{method.capitalize()} baseline - fixed sample index 0, not cherry-picked", fill="#a5c4d6")
    for j, title in enumerate(("Input", "Ground truth", "Predicted overlay", "Pixel errors")):
        d.text((left+j*(w+gap), 49), title, fill="#ecf4f8")
    for i, (sample, record, mask) in enumerate(rows):
        y = 68+i*(h+gap)
        d.text((12, y+5), sample.scenario.replace("_", " "), fill="#eaf4f8")
        status = {"review_required":"review", "no_anomaly_flagged":"not flagged",
                  "uninspectable":"uninspectable"}[record["status"]]
        d.text((12, y+22), status, fill="#87cfe2")
        panels = (Image.fromarray(sample.image).convert("RGB"),
                  Image.fromarray(sample.truth.astype(np.uint8)*255).convert("RGB"),
                  overlay(sample.image, mask, record["regions"]),
                  error_map(sample.truth, mask))
        for j, panel in enumerate(panels):
            # Nearest preserves mask classes; thumbnails are visualization only.
            image.paste(panel.resize((w,h), Image.Resampling.NEAREST), (left+j*(w+gap), y))
    y = height - 23
    for x, label, color in [(12,"TP","#41c38d"),(98,"FP","#f79e45"),(184,"FN","#e6536a")]:
        d.rectangle((x,y,x+12,y+12), fill=color)
        d.text((x+18,y), label, fill="#eef5f9")
    d.text((280,y), "All imagery generated locally", fill="#b9c9d4")
    # Lossless RGB keeps the three error classes and legend visibly distinct.
    image.save(path, optimize=True)


def write_html(report: dict, path: Path) -> None:
    def pct(value):
        return "N/A" if value is None else f"{100 * value:.2f}%"
    rows = []
    detail = []
    for method, result in report["results"].items():
        config = report["calibration"][method]["selected"]
        for split, m in result.items():
            total = m["overall"]
            rows.append(
                f"<tr><td>{escape(method)}</td><td>{escape(split)}</td>"
                f"<td>{config['threshold']} / {config['min_area']}</td>"
                f"<td>{total['inspectable_frames']}/{total['frames']}</td>"
                f"<td>{pct(total['pixel_iou'])}</td><td>{pct(total['frame_recall'])}</td>"
                f"<td>{pct(total['frame_specificity'])}</td><td>{total['abstained_frames']}</td></tr>"
            )
            for scenario, met in m["by_scenario"].items():
                detail.append(
                    f"<tr><td>{escape(method)}</td><td>{escape(split)}</td><td>{escape(scenario)}</td>"
                    f"<td>{met['frame_tp']}</td><td>{met['frame_fp']}</td><td>{met['frame_fn']}</td>"
                    f"<td>{met['frame_tn']}</td><td>{met['abstained_frames']}</td>"
                    f"<td>{pct(met['pixel_iou'])}</td><td>{pct(met['pixel_false_positive_rate'])}</td></tr>"
                )
    html = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Steel surface inspection | Synthetic evaluation</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#101d2d;color:#eef3f8;font:16px/1.5 system-ui,sans-serif}
main{max-width:1080px;margin:auto;padding:32px 20px}h1{font-size:clamp(25px,4vw,36px);line-height:1.2;margin-bottom:8px}
h2{font-size:21px;margin-top:30px;color:#90d3e7}.sub{color:#bbceda}a{color:#80d2eb}
.notice{border-left:4px solid #d5ab64;background:#203349;padding:12px 16px}
table{width:100%;border-collapse:collapse;font-size:14px}th,td{padding:9px 10px;text-align:left;border-bottom:1px solid #385063}
th{background:#203349}td:not(:first-child){font-variant-numeric:tabular-nums}
.scroll{overflow-x:auto}img{max-width:100%;height:auto;border-radius:8px;margin-top:8px}
</style><main><p class="sub">INDUSTRIAL COMPUTER VISION / PUBLIC ENGINEERING LAB</p>
<h1>Steel surface inspection</h1><p class="sub">Calibration-separated synthetic anomaly localization benchmark</p>
<p class="notice">All frames are generated textures. This is a classical contrast baseline, not a trained detector or a production-qualified inspection system. Review flags are advisory.</p>
<h2>Comparison of scoring methods</h2><div class="scroll"><table><thead><tr>
<th>Method</th><th>Split</th><th>Threshold / min area</th><th>Inspectable</th><th>Pixel IoU</th><th>Frame recall</th><th>Specificity</th><th>Abstained</th>
</tr></thead><tbody>""" + "".join(rows) + """</tbody></table></div>
<h2>Representative outputs</h2><img src="gallery.png" alt="Generated input, masks, overlays and error maps from selected gallery method">
<p class="sub">Predetermined sample index zero for each scenario; gallery method: """ + escape(report["gallery_method"]) + """. Cyan boxes enclose predicted regions; orange overlays are predicted pixels.</p>
<h2>Scenario-level evaluation</h2><div class="scroll"><table><thead><tr>
<th>Method</th><th>Split</th><th>Scenario</th><th>TP</th><th>FP</th><th>FN</th><th>TN</th><th>Abstained</th><th>Pixel IoU</th><th>Pixel FPR</th>
</tr></thead><tbody>""" + "".join(detail) + """</tbody></table></div>
<p class="sub">Frame confusion excludes uninspectable frames, which are counted separately. Undefined ratios are N/A.</p>
<h2>Machine-readable outputs</h2><p><a href="report.json">Evaluation JSON</a> · <a href="frames.csv">Per-frame CSV</a> · <a href="timing.json">Environment-specific timings</a></p>
</main></html>"""
    path.write_text(html, encoding="utf-8")
