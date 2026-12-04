# Recorded evaluation and verification

[Project overview](../README.md) · [V1 protocol](../docs/protocol.md) · [V2 protocol](../docs/protocol-v2.md) · [Final verified workflow](https://github.com/mahdi-gholampour/mahdi-gholampour/actions/runs/47209127683)

All images in this laboratory are procedurally generated. The evaluation concerns classical residual-based anomaly localization, not industrial model accuracy. The two protocols use different generated instances; compare methods within each protocol rather than treating V1/V2 as the same dataset.

## V1 diagnostic experiment

48 calibration / 72 standard test / 32 stress frames. Two methods, ten candidate configurations each.

| Method | Standard pixel IoU | Standard recall / specificity | Stress frame recall / specificity |
|---|---:|---:|---:|
| Global median | 10.41% | 100% / 50% | 12.50% / 0% |
| Local contrast | 81.93% | 100% / 100% | 18.75% / 0% |

V1 showed why gradient-only clean scenes and stress cases are necessary negative controls. Local contrast handled the standard illumination gradient but flagged all eight heavily striped clean frames and detected only three of sixteen defective stress frames. These observations motivated V2.

[V1 recorded metrics](v1-summary.json) · [V1 original runner gallery](v1-gallery.png) · [V1 timing](v1-timing.json) · [Original CI run](https://github.com/mahdi-gholampour/mahdi-gholampour/actions/runs/47208209242)

## V2 controlled iteration

80 new calibration / 72 new standard test / 32 new stress frames. Three methods, 24 candidates each; identical grid and selection objective for all three. No V2 evaluation frame participates in parameter selection.

### Standard set (72 inspectable frames)

| Method | Threshold / area | Pixel IoU | Pixel F1 | Frame recall | Specificity | Frame TP/FP/FN/TN |
|---|---:|---:|---:|---:|---:|---:|
| Global median | 28 / 12 | 11.68% | 20.91% | 97.92% | 50.00% | 47/12/1/12 |
| Local contrast | 28 / 12 | 64.69% | 78.56% | 95.83% | 100.00% | 46/0/2/24 |
| Robust detrending | 8 / 12 | 98.80% | 99.40% | 100.00% | 100.00% | 48/0/0/24 |

### Stress set (24 inspectable frames; eight blank-frame abstentions per method)

| Method | Threshold / area | Pixel IoU | Pixel F1 | Frame recall | Specificity | Frame TP/FP/FN/TN |
|---|---:|---:|---:|---:|---:|---:|
| Global median | 28 / 12 | 0.00% | 0.00% | 0.00% | 12.50% | 0/7/16/1 |
| Local contrast | 28 / 12 | 0.00% | 0.00% | 0.00% | 12.50% | 0/7/16/1 |
| Robust detrending | 8 / 12 | 65.90% | 79.45% | 87.50% | 100.00% | 14/0/2/8 |

| Stress scenario | Global | Local | Robust detrending |
|---|---:|---:|---:|
| Striped clean — correctly not flagged | 1/8 | 1/8 | 8/8 |
| Low contrast — defective frames flagged | 0/8 | 0/8 | 8/8 |
| Blurred scratch — defective frames flagged | 0/8 | 0/8 | 6/8 |
| Blank — quality-screen abstention | 8/8 | 8/8 | 8/8 |

The detrended method's 98.80% pooled standard-set pixel IoU reflects its compatibility with the synthetic additive texture model. Stress IoU is 65.90%; two blurred-scratch frames were missed. Even flagged frames may contain partially missed regions. The method is a useful controlled baseline, not a production decision rule. Its row/column estimation can absorb extended defects and may not generalize to nonlinear or non-directional textures.

![Actual V2 runner gallery, fixed sample index zero for each scenario](v2-gallery.png)

The complete [V2 metrics](v2-summary.json) contain the selected settings, aggregate and per-scenario results. [Example inspection JSON](example-inspection.json) is a real program output for a generated scratch frame, with SHA-256, 166 flagged pixels and a region box. [Gallery provenance](gallery-provenance.json) identifies the exact runner output.

### Timing scope

The initial V2 Python 3.12 run measured a 2.615 ms median and 2.796 ms p95 for the detrended method over its 72 standard frames (216 x 144). These are in-memory inspection durations including quality screening, scoring and region extraction, excluding file I/O, generation and rendering. They are environment-dependent and are not camera-to-PLC latency, sustained throughput or a line-speed claim. See [recorded timing](v2-timing.json).

## Final verification

| Check | Python 3.12 | Python 3.13 |
|---|---|---|
| Source compilation | PASS | PASS |
| Unit, protocol, CLI and visualization tests | 36/36 | 36/36 |
| V1 full benchmark contract (208 method/frame rows) | PASS | PASS |
| V2 full benchmark contract (312 method/frame rows) | PASS | PASS |
| Recorded settings and all scenario/aggregate metrics regression | PASS | PASS |
| Single-image inspection and mask accounting | PASS | PASS |
| Output artifact upload | PASS | PASS |

[Final GitHub Actions run](https://github.com/mahdi-gholampour/mahdi-gholampour/actions/runs/47209127683) has logs and downloadable complete output archives (including generated HTML reports, per-frame CSV, full calibration candidates, masks and overlays; artifact retention is 30 days). Permanent summaries, source and the actual final V2 gallery are committed here. CI reruns both protocols and compares the deterministic benchmark outputs to these recorded references; timing is deliberately excluded. Any intentional algorithm or dataset change requires explicit review and a new versioned reference.

## Subsequent dependency and regression verification

The shared public dependency audit flagged the original Pillow version. Pillow was upgraded to 13.0.0, image decoding was restricted explicitly to PNG, and a disguised non-PNG file rejection test was added. [Updated CI](https://github.com/mahdi-gholampour/mahdi-gholampour/actions/runs/47214535501) passed **37/37 tests** on Python 3.12 and 3.13, both full benchmark contracts and all recorded settings/metric regressions. Historical gallery images and timing retain their original provenance; this is a software/environment update, not a new experimental result. [Engineering verification](https://github.com/mahdi-gholampour/mahdi-gholampour/blob/238effb3b9df82210648e4bb39f7e52bd52afd45/docs/portfolio-verification.md).

## Scope and next qualification

No private research code or data are published. A real line pilot would require authorized representative factory imagery, independently annotated held-out batches, lighting/camera validation, calibrated decision criteria and safe integration with quality systems and operators. The generated benchmark is not an independent external dataset.

## First standalone repository run

[Run 47334332110](https://github.com/mahdi-gholampour/Steel-Surface-Inspection-Lab/actions/runs/47334332110) on commit `5f727a58e14cf1f4040828aaccad640ecabceb7e` reproduced both protocols and passed their reference comparisons in two pinned environments. [Structured verification](standalone-verification.json). The fixed historical gallery and timing files retain their original provenance; new artifacts have their own run-specific hashes. The gallery was visually reviewed and contains only generated inputs.
