# Independent verification protocol

The original public portfolio's recorded results remain historical. This standalone repository has its own workflow and uses clean virtual environments, pinned verification dependencies, Python compilation, a correctness-focused lint baseline, unit/CLI tests and combined line/branch coverage (floor 95%). Both full benchmark protocols, their deterministic reference metrics and a single-image record/mask check are exercised. Local Markdown paths, fixed evidence hashes and selected credential patterns in HEAD-reachable UTF-8 Git history are checked. The pinned runtime dependencies are audited for known advisories.

Installations are recorded by pip; this does not establish a universal hash-locked environment. The historical metrics and images are not replaced with invented standalone results. See [source snapshot](../evidence/source-snapshot.json), [workflow](../.github/workflows/standalone.yml) and [case study](case-study.md). No source material from the restricted research repositories is included. No security certification or actual factory validation is implied.

## Local preparation preflight

[Local preflight record](../evidence/local-preflight.json) reports actual execution before repository creation. The steel preflight used the available Pillow 12.3.0 rather than the pinned standalone Pillow 13.0.0; exact dependency, lint, coverage and independent workflow verification remain separate. The retail sample uses only the Python standard library.

## First independent CI baseline

[Run 47334332110](https://github.com/mahdi-gholampour/Steel-Surface-Inspection-Lab/actions/runs/47334332110) on commit `5f727a58e14cf1f4040828aaccad640ecabceb7e` completed successfully. [Structured evidence](../evidence/standalone-verification.json) records the verified job and artifact identifiers, coverage and scope.

Both 208-row V1 and 312-row V2 benchmark outputs passed the recorded settings/metric regression checks. Downloaded reports were identical between the two independent environments. The single-image result has 166 flagged pixels, equal to the mask count; the input digest also matches. NumPy 2.3.5, SciPy 1.17.0 and Pillow 13.0.0 were installed; the audit reported no known advisories among these three packages. All three artifacts were inspected. The full report JSON has additional metadata compared with the historical reference summary; comparison is of the recorded settings and metrics, not byte identity with the summary. All images are generated and the results are not production accuracy.

The preparation preflight and source snapshot are historical records, not current environment claims. No license grant or industrial qualification is implied.
