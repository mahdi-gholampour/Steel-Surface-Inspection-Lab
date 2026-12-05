# Steel Surface Inspection Lab

Help a quality reviewer decide which steel surface frames need review. The **classical lab** uses generated frames and known masks. A separate **Persian dashboard replay** preserves the research interface.

[Classical experiment](#classical-experiment-on-generated-frames) · [Persian dashboard and replay](#persian-dashboard-and-replay) · [Full evaluation and failure analysis](evidence/README.md)

## Classical experiment on generated frames

The synthetic V2 scratch goes to review. A clean example has no flag. The blank frame fails the quality gate, so its assessment is withheld.

![Generated scratch case with input, ground-truth mask, predicted overlay and predicted mask from the public V2 experiment](docs/showcase/scratch.webp)

*V2 detrended settings, seed 260412, index 0. The scratch sample has 166 true-positive, zero false-positive and zero false-negative pixels. [Selected sample records](docs/showcase/classical-results.json).*

[Clean sample · no anomaly flagged](docs/showcase/clean.webp) · [Blank sample · assessment withheld](docs/showcase/blank.webp) · [Full original V2 gallery](evidence/v2-gallery.png) · [Original V1 gallery](evidence/v1-gallery.png)

The complete experiment separates calibration, standard test and stress sets. V2 has 80 calibration, 72 standard-test and 32 stress frames. For the detrended V2 stress subset, 24 frames are inspectable. [Recorded summary](evidence/v2-summary.json) · [Evaluation protocol](docs/protocol-v2.md) · [Advisory JSON](evidence/example-inspection.json).

## Persian dashboard and replay

![Actual public Persian dashboard replay with synthetic counters, a generated frame, replay controls and mocked detector events](docs/showcase/persian-replay.webp)

*Public Chromium fixture on `83f0b11`, using a generated frame and mocked responses. The counters and timings on screen are fixture values.* Mohammad Mahdi Gholampour contributed to industrial surface-inspection R&D, including dataset and annotation review and evaluation. The public dashboard source traces to the industrial research revision `c062e9b`. [Replay source and scope](research/steel-dashboard/README.md) · [Research case study](https://github.com/mahdi-gholampour/mahdi-gholampour/blob/49a5eab1eeb2d3812a5f9d68daf0a0ebad1829e4/portfolio/steel-surface-defect-detection.md).

The dashboard and replay excerpt is separate from the AI-assisted classical lab above. Work/Codex ran the public fixture and recorded the gallery and replay evidence. The [classical detector](steel_inspection/detector.py), [test suite](tests) and [dashboard source](research/steel-dashboard/README.md) identify their distinct origins. The preserved research interface, history and non-model functionality can be inspected with public fixtures. The trained detector, original plant data and model weights are outside the public replay.

## Verified evaluation highlights

The first experiment exposed sensitivity to directional texture and weak or blurred anomalies. The subsequent V2 experiment compares three methods on fresh generated frames with a separate calibration set.

| Method | Threshold / area | Pixel IoU | Pixel F1 | Frame recall | Specificity | Frame TP/FP/FN/TN |
|---|---:|---:|---:|---:|---:|---:|
| Global median | 28 / 12 | 11.68% | 20.91% | 97.92% | 50.00% | 47/12/1/12 |
| Local contrast | 28 / 12 | 64.69% | 78.56% | 95.83% | 100.00% | 46/0/2/24 |
| Robust detrending | 8 / 12 | 98.80% | 99.40% | 100.00% | 100.00% | 48/0/0/24 |

*V2 standard synthetic set: 72 frames (48 defective, 24 clean), all inspectable.*

| Method | Threshold / area | Pixel IoU | Pixel F1 | Frame recall | Specificity | Frame TP/FP/FN/TN |
|---|---:|---:|---:|---:|---:|---:|
| Global median | 28 / 12 | 0.00% | 0.00% | 0.00% | 12.50% | 0/7/16/1 |
| Local contrast | 28 / 12 | 0.00% | 0.00% | 0.00% | 12.50% | 0/7/16/1 |
| Robust detrending | 8 / 12 | 65.90% | 79.45% | 87.50% | 100.00% | 14/0/2/8 |

*V2 stress set: 32 frames; all methods abstained on eight blank frames. Metrics above cover the 24 inspectable frames. The detrended baseline missed two blurred-scratch frames and is not qualified for real steel surfaces.*

[Full evaluation, failure analysis and reproducibility record](evidence/README.md)

## Engineering approach

- Reproducible, steel-like synthetic textures with generated defect masks.
- Global intensity-residual and two-scale local contrast baselines; a third robust row/column detrending method in the second protocol.
- Quality-screen abstention, deterministic connected components, mask localization and exclusive-coordinate boxes.
- Calibration-only parameter selection, independent simulator seeds for test, and separate stress scenarios.
- Pixel IoU, precision/recall/F1, frame confusion, abstention and scenario-level reporting.
- Traceable inspection JSON with image SHA-256, residual/mask PNGs and annotation overlay; HTML, JSON and CSV benchmark outputs.

```mermaid
flowchart TB
    A[Authorized PNG or generated frame] --> B[Input and quality screen]
    B -->|Inspectable| C[Selected residual method]
    C --> D[Threshold and components]
    D --> E[Advisory inspection record]
    B -->|Uninspectable| E
    E --> F[Operator review]
    G[Generated ground truth] --> H[Benchmark metrics]
    D --> H
    H --> I[HTML, JSON, CSV and gallery]
```

The operator review is represented by an advisory record, not an implemented factory control system.

## Standalone verification — recorded baseline

**37 tests per Python 3.12 / 3.13 environment · 96.18% combined line/branch coverage · both complete benchmark reference checks passed.** [Successful run](https://github.com/mahdi-gholampour/Steel-Surface-Inspection-Lab/actions/runs/47334332110) · [Structured verification](evidence/standalone-verification.json).

Both 208-row V1 and 312-row V2 benchmark outputs passed the recorded settings/metric regression checks. Downloaded reports were identical between the two independent environments. The single-image result has 166 flagged pixels, equal to the mask count; the input digest also matches. NumPy 2.3.5, SciPy 1.17.0 and Pillow 13.0.0 were installed; the audit reported no known advisories among these three packages. All three artifacts were inspected. The full report JSON has additional metadata compared with the historical reference summary; comparison is of the recorded settings and metrics, not byte identity with the summary. All images are generated and the results are not production accuracy.

## Quick start

From this directory, with Python 3.12 or 3.13:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m steel_inspection benchmark --protocol v2 --output outputs/benchmark
python -m steel_inspection inspect outputs/benchmark/example-input.png --config outputs/benchmark/selected-detrended.json --output outputs/single
```

Use new output directories for each run. After installation, runtime is local; no API keys, model downloads, GPU, external services or original data are required. On Windows activate the environment using its Scripts directory.

Open `outputs/benchmark/report.html` in a browser. The generated benchmark includes:

| Output | Purpose |
|---|---|
| report.json | Fixed protocol, selected settings, candidate scores, aggregate and scenario metrics |
| frames.csv | Per-frame method, scenario, advisory status and pixel confusion |
| gallery.png | Actual generated inputs, masks, predicted overlays and pixel-error views |
| selected-*.json | Settings selected exclusively on calibration |
| timing.json | Environment-specific in-memory inspection timing |
| example-input.png / example-truth.png | Reproducible generated example and mask |

The single-image command creates `inspection.json`, `mask.png`, `residual.png` and `overlay.png`. Quality-screen failures are explicitly marked uninspectable. A frame without a flag is not certified defect-free.

## Evaluation design

Two versioned experiments are retained. The initial V1 benchmark used 48 calibration, 72 test and 32 stress frames; two methods searched a ten-configuration grid. Its stress results motivated V2: 80 fresh calibration frames, 72 fresh standard test frames and 32 fresh stress frames, three methods and a 24-configuration grid per method. Calibration V2 includes challenging scenarios while held-out V2 instances use separate seeds. The simulator family is shared; neither experiment is a real-world benchmark. Run `--protocol v1` to reproduce the original experiment. See [V1 protocol](docs/protocol.md) and [V2 protocol](docs/protocol-v2.md).

## Structure

```text
steel_inspection/   Simulator, detector, metrics, reporting and CLI
tests/              Domain, protocol and subprocess checks
tools/              Benchmark contract and reference regression checks
evidence/           Recorded metrics, actual generated gallery and example inspection JSON
docs/               Protocol, provenance and qualification boundaries
```

## Provenance and intended use

This is a new AI-assisted public engineering extension inspired by the industrial inspection problem, written independently from the restricted steel and print-quality research. It uses classical image processing, not a trained deep-learning model. All examples are procedural, and the simulator is not representative evidence of real hot-rolled steel production. The sample demonstrates traceable inspection and evaluation design; it does not claim production accuracy, camera/PLC integration, manufacturing deployment or industrial certification.

The model-backed original remains restricted. The public research subdirectory carries an authorized dashboard and deterministic replay excerpt, with its own provenance. The classical lab runs independently. The connected [Quality Operations Hub](https://github.com/mahdi-gholampour/Quality-Operations-Hub) consumes an advisory inspection JSON through a validated import boundary. See [the cross-repository case study](https://github.com/mahdi-gholampour/mahdi-gholampour/blob/main/docs/inspection-to-incident.md) and its reproducible checks. The integration does not automatically accept or reject products.

## Standalone verification

[Case study](docs/case-study.md) · [Verification protocol](docs/verification.md) · [Source snapshot](evidence/source-snapshot.json)

This repository is prepared from the already-public parent snapshot, preserving the application, original test code, fixtures and recorded evidence. Repository-specific documentation and CI are adapted for independent use. Historical measurements apply only to their cited original runs. The first standalone run is now recorded above; future changes require their own verification.

Historical context: [original parent benchmark run](https://github.com/mahdi-gholampour/mahdi-gholampour/actions/runs/47209127683) · [historical dependency remediation](https://github.com/mahdi-gholampour/mahdi-gholampour/actions/runs/47214535501) · [parent verification](https://github.com/mahdi-gholampour/mahdi-gholampour/blob/main/docs/portfolio-verification.md).
