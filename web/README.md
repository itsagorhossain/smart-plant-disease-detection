# Smart Plant Disease Detection — custom web preview

Academic ML project. This is a staging preview, not a new validated disease model. The existing six-label MobileNetV2 disease ONNX and experimental two-crop ONNX router are unchanged. Model bytes are checked against SHA-256 before inference. The rejected Face Guard and experimental Input Validator are deliberately not used. Unsupported crops and objects can still be accepted if a user incorrectly confirms them. The UI explicitly warns of this. Healthy predictions and low/mismatched scores are withheld using the original conservative policy. Historical accuracy is not new combined-system accuracy.

## Local start (Windows)
Extract the ZIP. Open CMD in the directory containing index.html. Run:

    py -3.12 -m http.server 8506 --bind 127.0.0.1

Open http://localhost:8506/ in Chrome or Edge. No new training, Node install, or Python package installation is needed to serve this static UI. Internet is needed to load pinned ONNX Runtime Web 1.22.0 from jsDelivr (including its WASM files). Browser camera requires localhost or HTTPS and permission. Use camera or gallery. Image bytes are not intentionally sent to any server by the app; the external runtime is third-party JavaScript. Do not use private images during staging tests.

## Release gates
1. Check rice and tomato images with real inference; test mismatched and Other selections, invalid image, changing inputs, camera permission, mobile layout, network errors.
2. Compare browser output to original Python runtime using qa/reference.py and qa/verify.html (Python with existing ONNXRuntime, Pillow and NumPy). Canvas resize differs from Pillow; parity is not established. Compare diverse representative images, including borderline cases. Any difference in crop, top label, conservative decision, or score difference >0.02 is a review signal, not a substitute for validation. Use fresh independent data for any accuracy claim.
3. After local testing, host on Vercel using a separate branch/project (Framework Preset: Other; no build/install command; output directory root). Verify actual deployment and mobile camera before switching the public link. Do not remove the existing Streamlit repository or deploy an untested build.

## Verification status
- SHA-256 matched the metadata for both ONNX model files.
- JavaScript syntax and 50 selection cases plus 7 score checks passed using Node.
- Real browser test not completed: managed Chromium blocked local test navigation; npm registry access also unavailable in the build environment. No ONNX Web Runtime inference, screenshot-based layout verification or camera test can be claimed here.
- Hosted deployment not performed. Unknown-crop / non-leaf detection unresolved. No new accuracy claim.

References: original project knowledge base includes source links. ONNX Runtime Web documentation: https://onnxruntime.ai/docs/tutorials/web/deploy.html ; Vercel static build documentation: https://vercel.com/docs/builds/configure-a-build .
