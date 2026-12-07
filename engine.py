"""Validated input and frozen CPU inference."""
from pathlib import Path
import hashlib, json, io, warnings
import numpy as np
from policy import decide
from PIL import Image, ImageOps
ROOT=Path(__file__).resolve().parent
MAX_BYTES=10*1024*1024
MAX_PIXELS=24_000_000

def load_image(data):
    if not data or len(data)>MAX_BYTES: raise ValueError('Choose an image up to 10 MB.')
    with warnings.catch_warnings():
        warnings.simplefilter('error', Image.DecompressionBombWarning)
        with Image.open(io.BytesIO(data)) as im:
            if im.format not in ('JPEG','PNG','WEBP'): raise ValueError('Use JPEG, PNG or WebP.')
            w,h=im.size
            if min(w,h)<32 or w*h>MAX_PIXELS or max(w,h)/min(w,h)>10: raise ValueError('Use a clear leaf photo with reasonable dimensions.')
            im.verify()
        with Image.open(io.BytesIO(data)) as im:
            return ImageOps.exif_transpose(im).convert('RGB')

def preprocess(im,meta):
    w,h=im.size;s=meta['resize_short'];c=meta['crop_size']
    size=(s,int(s*h/w)) if w<=h else (int(s*w/h),s)
    im=im.resize(size,Image.Resampling.BILINEAR);w,h=im.size
    l,t=round((w-c)/2),round((h-c)/2)
    x=np.asarray(im.crop((l,t,l+c,t+c)),dtype=np.float32)/255
    return ((x-np.array(meta['mean'],np.float32))/np.array(meta['std'],np.float32)).transpose(2,0,1)[None].astype(np.float32)

def load_model():
    import onnxruntime as ort
    model=ROOT/'model/model.onnx';meta=json.loads((ROOT/'model/model_metadata.json').read_text())
    if hashlib.sha256(model.read_bytes()).hexdigest()!=meta['sha256'] or not meta['export_check_pass'] or meta['threshold']!=0.5 or not meta['definitive_predictions_enabled']:
        raise ValueError('Model verification failed.')
    options=ort.SessionOptions();options.intra_op_num_threads=2
    return ort.InferenceSession(str(model),sess_options=options,providers=['CPUExecutionProvider']),meta

def classify(im,session,meta,crop):
    logits=np.asarray(session.run(None,{'image':preprocess(im,meta)})[0][0],dtype=np.float64)
    if logits.shape!=(len(meta['labels']),) or not np.isfinite(logits).all():raise ValueError('Invalid model output.')
    scores=np.exp(logits-logits.max());scores/=scores.sum()
    return decide(scores,meta['labels'],crop)
