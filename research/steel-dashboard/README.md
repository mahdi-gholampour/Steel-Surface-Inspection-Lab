# Steel Surface Defect Detection dashboard source

From Steel-Surface-Defect-Detection at source SHA c062e9bb5b55f2433ec2523a8674a66bdf59021c. This edition preserves the original Persian web interface, non-model image and reporting functions, deterministic replay selection and history code, and the original browser fixture driven by simulated API responses. The primary inspection lab at the repository root keeps its existing implementation and interface.

```sh
python -m pip install -r requirements-test.txt playwright==1.65.3
python -m playwright install chromium
python -m unittest discover -s tests -v
python qa/browser_fixture.py
```

The browser fixture renders the original dashboard code with mock input and a generated image. It exercises eight viewport sizes, replay controls and fullscreen. The original transport server and the code for model loading, output parsing and direct inference are excluded. The isolated image and logging code does not execute Ultralytics or require a model. Reference: [Ultralytics licensing](https://www.ultralytics.com/license). No model, original image, confidential data or new open-source license is distributed. The original model-dependent application and its Git history remain private.

[Historical owner-reported single-image smoke result](docs/real-model-smoke.md) applies to the original model-backed application. Fixture output does not establish model accuracy, factory throughput or deployment.
