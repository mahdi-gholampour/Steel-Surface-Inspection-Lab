# Case study — from inspection evidence to a review decision

## Industrial problem

A flagged image is not equivalent to a verified defective product. An inspection pipeline must separate poor acquisition from an anomaly and preserve traceable evidence for an authorized human review.

## Design and experiment

Three classical residual methods were compared using distinct generated calibration and evaluation sets. The maintained V2 protocol measures pixel localization, frame confusion, abstention and scenario-level performance. Robust detrending reached 98.80% pooled pixel IoU on the 72 standard generated frames, but 65.90% on the 24 inspectable stress frames. Two blurred-scratch frames were missed. These recorded results show the importance of stress scenarios, not a production accuracy estimate.

The local single-image path writes a structured advisory JSON record, mask and overlay; its digest and pixel accounting can be checked. The public parent portfolio separately exercises the contract against a quality-incident application. No automated acceptance, rejection or equipment actuation is demonstrated.

## Reproduction and limits

[Full recorded metrics](../evidence/README.md) · [Protocol](protocol-v2.md) · [Detector source](../steel_inspection/detector.py) · [Quick start](../README.md#quick-start)

An actual qualification would require authorized representative imagery, independent batch-level annotations, camera and lighting validation, accepted error limits, and a read-only pilot with human-approved decisions. There is no claim of deployment, measured factory savings or owner proficiency established by AI-assisted code alone.
