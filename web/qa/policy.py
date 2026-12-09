"""Conservative display policy; not a separate crop/OOD classifier."""
import numpy as np
POLICY_VERSION = 'conservative-1'
MIN_SCORE = 0.80
MIN_CROP_SCORE = 0.90
MIN_MARGIN = 0.30

def decide(scores, labels, crop, min_score=MIN_SCORE, min_crop_score=MIN_CROP_SCORE, min_margin=MIN_MARGIN, withhold_healthy=True):
    scores=np.asarray(scores,dtype=np.float64)
    if scores.shape!=(len(labels),) or not np.isfinite(scores).all() or (scores<0).any() or not np.isclose(scores.sum(),1.0,atol=1e-5):
        raise ValueError('Invalid prediction scores.')
    prefix=crop.lower()+'_'
    if not any(l.startswith(prefix) for l in labels): raise ValueError('Unsupported crop.')
    i=int(scores.argmax()); label=labels[i]; score=float(scores[i]); ordered=np.sort(scores)
    crop_score=float(sum(s for l,s in zip(labels,scores) if l.startswith(prefix)))
    margin=float(ordered[-1]-ordered[-2])
    reason=None
    if not label.startswith(prefix): reason='crop_mismatch'
    elif withhold_healthy and label.endswith('_healthy'): reason='healthy_unconfirmed'
    elif score<min_score: reason='low_score'
    elif crop_score<min_crop_score: reason='crop_uncertain'
    elif margin<min_margin: reason='close_predictions'
    return {'label':label if reason is None else 'inconclusive','score':score,'reason':reason,'crop_score':crop_score,'margin':margin,'scores':dict(zip(labels,map(float,scores)))}
