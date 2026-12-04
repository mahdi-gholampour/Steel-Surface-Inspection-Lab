# Evaluation protocol and industrial relevance

## Design

This independently authored, AI-assisted portfolio laboratory uses only procedural steel-like grayscale textures and generated masks. No private research implementation, factory data, unpublished results, weights or customer information are distributed. It is not a trained AI model.

1. Input contract: 8-bit grayscale/RGB PNG, bounded dimensions and file size; one frame per request.
2. Image-quality screen: abstain at >=20% near-clipped pixels or grayscale standard deviation below 2. These are illustrative heuristics, not camera calibration.
3. Compare global absolute residual from frame median against max absolute residual from 17x17 and 43x43 reflected local means.
4. Threshold residual, retain 8-connected components above a minimum area, produce exclusive xyxy boxes and region pixel counts.
5. Produce operator-review status and machine-readable record with image SHA-256, settings and regions. No automatic product acceptance or rejection.

## Predeclared simulator and selection

The seed hierarchy uses simulator version, base seed 260412, split, scenario and sample index. Each generated frame is 216 x 144. The backgrounds include rolling-like bands, noise and intensity gradients; synthetic dark/bright lines, pit-like clusters and irregular patches provide exact pre-blur masks. The generator is shared across splits, so independence is only at the generated-instance level, not real manufacturing-domain independence.

| Split | Frames | Purpose |
|---|---:|---|
| Calibration | 48 | 8 per clean, gradient, scratch, pits, patch, mixed |
| Test | 72 | 12 per same six scenarios, different random streams |
| Stress | 32 | 8 per striped clean, low contrast, blurred scratch, blank |

For each method, calibrate over thresholds [12,16,20,24,28] and minimum areas [6,12] using only calibration. Maximize 0.6 pooled pixel F1 + 0.4 frame balanced accuracy; ties prefer higher threshold and area. Test and stress results do not participate in selection. No model is trained. The protocol is fixed for this published experiment; this is not blinded independent validation and future revisions should reserve new seeds. Blur stress retains the pre-blur footprint as ground truth, a stricter localization target.

## Metrics

Frame TP/FP/FN/TN compare whether a frame contains any generated defect and whether the baseline flags any region. Pixel counts compare Boolean masks. Pixel IoU = TP/(TP+FP+FN), pixel F1 = 2TP/(2TP+FP+FN), pixel FPR = FP/(FP+TN). Frame balanced accuracy averages sensitivity and specificity. Pooled pixel metrics weight pixels equally, not defects or images equally. Undefined denominators remain JSON null. Uninspectable frames require review but are excluded from pixel and frame confusion; they are counted separately, including defective abstentions. Review-only decisions are not production reject rates.

Each evaluation records the complete per-frame table, per-scenario metrics, calibrated configurations, visual overlays and timing. Gallery images use sample index zero in every test/stress scenario, including difficult cases; no visual sample is selected based on measured success.

## Connection to Industry 4.0

A production design could connect a calibrated acquisition station to an edge inspection service, route advisory events to a quality information system, store evidence alongside batch/coil identifiers, and let an authorized operator resolve anomalies. This repository implements the image-to-advisory-record boundary only. It has no live camera, PLC/SCADA/MES connection, batch database, access-control service, uptime assurance or physical-control output.

A real pilot would require permission-cleared representative images, independently reviewed masks, held-out production batches, nuisance-factor testing, camera/lighting calibration, defect-specific recall and false-alarm criteria agreed with quality engineers, sustained latency measurements and validation of operator workflow. Timing here measures the complete in-memory software inspection of a small generated image on the executing environment, not line speed. The local baseline can flag non-defect texture or miss weak/wide/blurred defects; scores are residual magnitudes, not calibrated probabilities.

## Public background references

- Northeastern University, [NEU surface defect database](https://faculty.neu.edu.cn/songkc/en/zdylm/263265/list/) — motivates the steel-surface problem, nuisance variation and defect shapes; no NEU images used.
- Bergmann et al., [MVTec AD, CVPR 2019](https://openaccess.thecvf.com/content_CVPR_2019/html/Bergmann_MVTec_AD_--_A_Comprehensive_Real-World_Dataset_for_Unsupervised_Anomaly_Detection_CVPR_2019_paper.html) — industrial anomaly localization with pixel-level annotation; no MVTec images used.
- [scikit-image thresholding guide](https://scikit-image.org/docs/stable/auto_examples/applications/plot_thresholding_guide.html) — background variation motivates local thresholding; this lab implements its own residual-based baseline with SciPy.
