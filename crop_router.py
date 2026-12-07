"""Experimental two-crop suggestion. Never an unknown-input detector."""
import json, hashlib
import numpy as np
from engine import ROOT, preprocess

def load_router():
    import onnxruntime as ort
    path=ROOT/'model/crop_router.onnx'
    meta=json.loads((ROOT/'model/crop_router_metadata.json').read_text())
    if meta['classes'] != ['rice','tomato'] or hashlib.sha256(path.read_bytes()).hexdigest()!=meta['onnx_sha256']:
        raise ValueError('Crop router verification failed.')
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=2
    return ort.InferenceSession(str(path),sess_options=opts,providers=['CPUExecutionProvider'])

def suggest_crop(im, session):
    # Frozen export preprocessing; output already contains probabilities.
    meta={'resize_short':256,'crop_size':224,'mean':[.485,.456,.406],'std':[.229,.224,.225]}
    x=preprocess(im,meta)
    p=np.asarray(session.run(['crop_probabilities'],{'image':x})[0],dtype=np.float64)
    if p.shape!=(1,2) or not np.isfinite(p).all() or (p<0).any() or (p>1).any() or not np.isclose(p.sum(),1.,atol=1e-5):
        raise ValueError('Invalid crop probabilities.')
    i=int(p[0].argmax())
    return ('Rice','Tomato')[i],float(p[0,i])
