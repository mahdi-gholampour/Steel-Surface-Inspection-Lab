# Real model smoke test

**Date:** December 3, 2026  
**Evidence:** Terminal output supplied by the project owner from the original local Mac environment. The checkpoint and validation data remain local; this run was not independently repeated in the review environment.

## Commands

```bash
../.venv-b1/bin/python server.py --check
../.venv-b1/bin/python verify_real_demo.py --device mps
```

## Reported results

| Item | Result |
| --- | --- |
| Checkpoint availability | true |
| Loaded during readiness check | false (presence check only) |
| Model | YOLO26s |
| Device | Apple MPS |
| Input dimensions | 400 × 400 |
| Predicted detections | 2 |
| Full processing time | 1,313.672 ms |
| Prediction pipeline time | 1,312.465 ms |
| Ultralytics-reported inference time | 5.186 ms |
| Test outcome | REAL MODEL SMOKE PASS |
| Held-out TEST data accessed | No, per script output |
| Industrial camera / PLC connected | No / No |

The original script validates checkpoint fingerprint presence, numeric timing contracts, bounding-box coordinates and confidence ranges. Personal filesystem paths and the source image identifier are omitted from this portfolio record.

## Interpretation

A successful single-image smoke test establishes that the local checkpoint and inference pipeline can execute in the reported environment. The two predicted boxes have not been compared against ground truth here. The timing figures have different scopes and cannot establish sustained frame rate, real-world detection accuracy or production readiness. A repeated warm-run benchmark, held-out accuracy evaluation and real production-line integration remain separate tasks.
