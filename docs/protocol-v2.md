# Robustness experiment — V2

V1 exposed high false positives on directional stripes and missed weak or blurred anomalies. V2 is an explicitly subsequent engineering experiment, not an attempt to retrospectively relabel or hide the V1 results.

## Change and rationale

The third scoring method estimates an additive row/column background using two median-polish passes. In each pass the row median and then the column median are subtracted; the absolute residual is the score. This is a deliberately simple robust alternative for directional rolling-like texture and illumination variation. It can absorb anomalies covering much of a row or column and may fail for non-additive, irregular or spatially varying texture. It does not learn from masks.

## New protocol

The simulator geometry and procedural scenarios are unchanged. V2 uses distinct random-stream IDs 4, 5 and 6 for calibration, standard test and stress, respectively; V1 used 1, 2 and 3. The V2 calibration set has 8 images per each of the ten standard and stress scenarios (80). The V2 standard test set has 12 per each of the six standard scenarios (72); V2 stress has 8 per each of four challenge scenarios (32). No V1 test or stress image participates in V2 calibration.

All three methods select settings independently from the same expanded grid: thresholds [6,8,10,12,16,20,24,28], minimum areas [6,12,24]. The objective and tie-break remain the same as V1. Only V2 calibration scores select parameters; V2 test/stress outputs are not used in that selection.

The expanded calibration and new scoring method were motivated by V1 diagnostics. The V2 test/stress scenes are new generated instances, but the challenge categories and simulator are known from V1. Therefore this demonstrates a controlled iteration, not blind independent scientific evidence or real-world generalization.

## Reproduction

```bash
python -m steel_inspection benchmark --protocol v1 --output outputs/v1
python -m steel_inspection benchmark --protocol v2 --output outputs/v2
python tools/check_benchmark.py outputs/v1
python tools/check_benchmark.py outputs/v2
```

Compare all three V2 methods on identical test/stress instances, not V1 against V2 as if the data were identical. The V2 gallery uses the detrended method on predetermined sample index zero. Full reports retain per-scenario metrics, every calibration candidate, per-frame confusion counts and separate abstention counts. The benchmark reports no physical reject or line-speed performance.

See [V1 protocol](protocol.md) for formulas, measurement scope, responsible use and references.
