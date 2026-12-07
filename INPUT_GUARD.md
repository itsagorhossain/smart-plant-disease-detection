# Limited input face guard

The crop classifier is binary (rice/tomato) and is not an out-of-distribution detector. Both uploaded images and camera captures now pass a local OpenCV frontal-face cascade before crop suggestion. Detected faces disable crop selection and disease assessment; previous assessment state is cleared by the existing guard. If the face check fails to run, assessment is blocked. No face identity or biometric matching is performed. No user test photo is included.

The existing ONNX models, disease scores, and crop-selection policy remain unchanged. A cropped screenshot face and three solid-color synthetic negatives were tested in a local OpenCV environment. These are smoke checks only; face recall, leaf false-positive rate, hosted deployment, and broader non-leaf rejection are not established. Non-face objects, other crops, obscured faces, and unsupported conditions may still be misclassified. This is an academic research prototype.
