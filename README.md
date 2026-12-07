# Smart Plant Disease Detection

Bengali farmer-friendly web application with a conservative result-display policy. The original ONNX weights, preprocessing, model metadata, and source-linked knowledge base are unchanged. The historic 50% threshold remains in the original metadata for reproducibility; `policy.py` applies the new, stricter application rule. No external web service is needed for local inference.

## Start on Windows

Open Command Prompt in the extracted folder containing `app.py`:

```cmd
py -3.12 -m streamlit run app.py --server.address 127.0.0.1
```

If dependencies are missing, run `py -3.12 -m pip install -r requirements.txt` first. Keep Windows security enabled. Python 3.12, Microsoft Visual C++ Redistributable x64 and pandas 2.3.3 were used successfully in earlier local testing. Visit http://127.0.0.1:8501. Keep CMD open.

## Conservative policy

Require top score >= 0.80, selected-crop score sum >= 0.90, top-two margin >= 0.30, and crop agreement. All healthy-class outputs are withheld as inconclusive; no disease-specific recommendation is shown for rejected results. This is a display policy, not a new trained model, independent crop detector or validated unknown-image detector. Even high-score results may be wrong. The raw model's historical accuracy is unchanged.

`reliability_evaluation.json` records the validation threshold scan and retrospective replay of the four stored prediction CSVs, with hashes. `replay_policy.py` reproduces these results. The previous test results were already known when redesign began, so fresh independent validation is needed. In particular, external tomato coverage is only 3.5%; the release is not a field-ready diagnostic solution. See the evidence tab for both old and new metrics.

## Verification

Syntax and synthetic policy, preprocessing and input checks pass using `python test_engine.py`. The ONNX file and original metadata are byte-for-byte unchanged. The user must still test the new UI and actual inference locally; Streamlit and ONNX Runtime are not installed in the build environment. Retraining with diverse, independently labeled images and a separate crop/unknown gate remains future work. No pesticide product or dose is prescribed.

## Responsive Bengali interface

The current interface is an actual Streamlit update, not a screenshot or design mockup. `app.py` renders the updated header, hero, compact feature cards, tab navigation and the original functional upload and inference workflow. `styles.css` controls the layout, stronger Bengali heading and body typography, and mobile stacking. No remote fonts, scripts or images are required. The font stack prefers Hind Siliguri or Noto Sans Bengali when installed, then Windows Nirmala UI; the exact appearance depends on local fonts. The header subtitle and research-project badge were removed, the class-count detail and held-out sample detail were moved to the evidence tab, and the full external-performance warning is now in that tab. A shorter warning remains near the upload section and warnings remain beside results for safe use.

The model, policy, knowledge base, evaluation evidence and original model metadata were preserved byte-for-byte. Python syntax, synthetic inference-policy checks, and a Chromium rendering of the extracted HTML/CSS layout at widths 320–1440px were checked. The Chromium check was a layout fixture with representative Streamlit containers, not a live Streamlit session. Actual desktop/mobile Streamlit testing on the target computer remains necessary. No new model training or accuracy improvement is claimed.

## Hero visual update
The local text-free photographic-style illustration (AI-generated, not a documentary photograph) is 1448 × 1086 pixels. External photography download was unavailable in the build environment. Artwork is bundled as assets/hero-crops.webp, embedded locally at runtime, and requires no internet connection. The hero is full-bleed on desktop, with a gradient transition to the text area, and stacks at its native aspect ratio on mobile. The model, decision policy, evidence and content are unchanged. Layout verification uses Chromium with the exact header and hero HTML/CSS in a fixture; live Streamlit testing remains pending.

## Cloud deployment

Use Streamlit Community Cloud (free tier) and a GitHub repository. Keep the repository private to protect the academic source files; only this application bundle is needed. The app can be made public separately in Streamlit's Sharing settings if desired. Use the `main` branch, entrypoint `app.py`, Python 3.12 and no secrets. `packages.txt` installs Bengali font support and the Linux OpenMP runtime. A custom `streamlit.app` subdomain is subject to availability. Free hosting may sleep or have resource limits; keep the local demo as backup.

See `DEPLOYMENT.md` for setup and verification. This package is prepared for deployment, not yet published. Synthetic policy checks and hash checks have passed; full cloud dependency installation and inference remain unverified in the build environment.

## Dataset attribution

Development data were drawn from the publisher-designated original-image folders of the following CC BY 4.0 deposits (see project research archive for full citations and provenance):

- Rice Leaf Disease and Pest Dataset Overview, version 1: https://doi.org/10.17632/vwv3nry3wr.1
- Plant Leaf Freshness and Disease Detection Dataset From Bangladesh, version 1: https://doi.org/10.17632/n67gctmjyj.1

Images were selected by label, audited, split by identified image groups, and used to train the model. No raw dataset images are included in this deployment bundle. Hero artwork is AI-generated, not a field photograph. Third-party libraries retain their respective licenses. No license granting reuse of the academic project itself is asserted here.
