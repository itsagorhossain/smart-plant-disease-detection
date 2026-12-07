# Experimental crop-suggestion update

The disease ONNX model, policy, preprocessing, and knowledge base are unchanged. The existing 86.56% result is historical internal disease classification accuracy on 424 images, not accuracy of the combined system. External disease classification results remain 64.47% (rice) and 63.25% (tomato). The separate two-crop router agreed with its previous implementation on 96 parity samples. It is not an unknown-image detector. User confirmation is mandatory; mismatched crop selection disables disease assessment and clears old results. Healthy predictions continue to be withheld. This is an academic research prototype, not a diagnostic service.

Before merging this staging branch, add model/crop_router.onnx (8,873,908 bytes, SHA-256 f09a427680f633d670aff3e584be9de01f3b55ecdfb1ef98753c62c2d674bb76). Do not deploy without it.

Run python test_crop_selection.py, python test_crop_router.py, and python test_engine.py. Verify both CPU model loads and smoke-test the public app after deployment. Automatic non-leaf/unknown-condition detection and fresh independent end-to-end evaluation are incomplete.
