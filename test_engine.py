import io,json
import numpy as np
from PIL import Image
from engine import ROOT,load_image,preprocess,classify
meta=json.loads((ROOT/'model/model_metadata.json').read_text())
b=io.BytesIO();Image.new('RGB',(320,240),'green').save(b,format='PNG');im=load_image(b.getvalue())
assert preprocess(im,meta).shape==(1,3,224,224)
class Fake:
 def __init__(self,z):self.z=z
 def run(self,*args):return [np.array([self.z])]
assert classify(im,Fake([9,0,0,0,0,0]),meta,'Rice')['label']=='rice_blast'
assert classify(im,Fake([9,0,0,0,0,0]),meta,'Tomato')['label']=='inconclusive'
assert classify(im,Fake([0]*6),meta,'Rice')['label']=='inconclusive'
try:load_image(b'bad image')
except Exception:pass
else:raise AssertionError('invalid image accepted')
print('Synthetic preprocessing, invalid input, threshold and crop mismatch checks passed.')
from policy import decide
labels=meta['labels']
# Reported failure scenario: 59.4% rice healthy prediction; must not display healthy.
r=decide([.15,.10,.594,.06,.05,.046],labels,'Rice')
assert r['label']=='inconclusive' and r['reason']=='healthy_unconfirmed'
assert decide([.001,.001,.001,.001,.001,.995],labels,'Tomato')['label']=='inconclusive'
assert decide([.80,.01,.01,.16,.01,.01],labels,'Rice')['reason']=='crop_uncertain'
assert decide([.75,.15,.04,.03,.02,.01],labels,'Rice')['reason']=='low_score'
assert decide([.90,.04,.02,.02,.01,.01],labels,'Rice')['label']=='rice_blast'
assert decide([.90,.04,.02,.02,.01,.01],labels,'Tomato')['reason']=='crop_mismatch'
print('Conservative decision policy checks passed.')
