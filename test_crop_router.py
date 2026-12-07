import numpy as np
from PIL import Image
from crop_router import suggest_crop
im=Image.new("RGB",(320,240),"green")
class Fake:
    def __init__(self,p): self.p=p
    def run(self,names,inputs):
        assert names==['crop_probabilities'] and inputs['image'].shape==(1,3,224,224)
        return [np.array([self.p])]
assert suggest_crop(im,Fake([.8,.2]))[0]=='Rice'
assert suggest_crop(im,Fake([.1,.9]))[0]=='Tomato'
for p in ([float("nan"),.2],[.8,.8],[-.1,1.1],[.2,.3,.5]):
    try: suggest_crop(im,Fake(p))
    except ValueError: pass
    else: raise AssertionError("invalid crop output accepted")
print("Mock crop router tests PASS")
