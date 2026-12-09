"""Generate reference scores locally from the original Python preprocessing and ONNX models.
Usage: py -3.12 qa/reference.py path/to/image1.jpg path/to/image2.jpg
Outputs qa/reference_results.json. Images are never copied or uploaded.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
import engine,crop_router
from policy import decide
root=Path(__file__).resolve().parents[1]
engine.ROOT=crop_router.ROOT=root
crop_session=crop_router.load_router(); disease_session,meta=engine.load_model()
rows=[]
for name in sys.argv[1:]:
    p=Path(name); data=p.read_bytes(); im=engine.load_image(data)
    x=engine.preprocess(im,meta)
    cp=np.asarray(crop_session.run(['crop_probabilities'],{'image':x})[0][0],dtype=float)
    logits=np.asarray(disease_session.run(None,{'image':x})[0][0],dtype=float)
    scores=np.exp(logits-logits.max());scores/=scores.sum();crop=('Rice','Tomato')[int(cp.argmax())]
    rows.append({'name':p.name,'sha256':hashlib.sha256(data).hexdigest(),'crop':crop,'crop_scores':cp.tolist(),'disease_scores':scores.tolist(),'decision':decide(scores,meta['labels'],crop)['label']})
if not rows:raise SystemExit('Provide at least one image path.')
out=root/'qa/reference_results.json';out.write_text(json.dumps(rows,indent=2));print(out)
