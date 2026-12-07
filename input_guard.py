"""Limited face-presence screen, not identity recognition or a general leaf detector."""
import cv2
import numpy as np
from PIL import Image

def contains_face(im):
    rgb = im.convert('RGB')
    rgb.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
    gray = cv2.cvtColor(np.asarray(rgb), cv2.COLOR_RGB2GRAY)
    detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    if detector.empty():
        raise RuntimeError('Face detector unavailable')
    faces = detector.detectMultiScale(cv2.equalizeHist(gray), scaleFactor=1.05, minNeighbors=5, minSize=(32, 32))
    return len(faces) > 0
