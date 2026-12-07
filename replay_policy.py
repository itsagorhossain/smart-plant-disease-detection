"""Replay frozen prediction CSVs; select threshold on validation only.
Usage: python replay_policy.py VALIDATION.csv INTERNAL.csv RICE.csv TOMATO.csv
"""
import csv, json, sys, hashlib
from pathlib import Path
from policy import decide, MIN_SCORE, MIN_MARGIN, MIN_CROP_SCORE
LABELS=['rice_blast','rice_tungro','rice_healthy','tomato_bacterial_spot','tomato_spotted_wilt','tomato_healthy']
def read(p):
    with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def measure(rows,t,old=False):
    n=len(rows); accepted=correct=wrong_healthy=0
    for r in rows:
        scores=[float(r['score_'+l]) for l in LABELS]
        pred=LABELS[max(range(len(scores)),key=scores.__getitem__)]
        assert pred==r['predicted_label']
        if old: label=pred if max(scores)>=.5 else 'inconclusive'
        else: label=decide(scores,LABELS,r['true_label'].split('_')[0],min_score=t)['label']
        if label!='inconclusive':
            accepted+=1;correct+=label==r['true_label'];wrong_healthy+=label.endswith('_healthy') and label!=r['true_label']
    return dict(n=n,accepted=accepted,correct=correct,incorrect=accepted-correct,rejected=n-accepted,coverage=accepted/n,accepted_accuracy=correct/accepted if accepted else None,wrong_healthy=wrong_healthy)
def run(paths):
    val=read(paths[0]);grid=[round(.5+i*.05,2) for i in range(10)]
    scan=[dict(threshold=t,**measure(val,t)) for t in grid]
    feasible=[m for m in scan if m['accepted_accuracy'] is not None and m['accepted_accuracy']>=.98 and m['coverage']>=.30]
    selected=max(feasible,key=lambda m:(m['coverage'],m['accepted_accuracy'],m['threshold']))['threshold']
    assert selected==MIN_SCORE
    return {'method':'Post-hoc policy redesign. Suppress healthy labels by design; require crop agreement, crop score >= 0.90 and top-two margin >= 0.30. Choose maximum coverage on validation among thresholds 0.50 to 0.95 in steps of 0.05 with accepted accuracy >=98% and coverage >=30%. Fixed design criteria are engineering choices, not proof of calibration or OOD detection. Correct user-selected crop simulated using true-label prefix. Old benchmark is original score >=0.50 without UI crop check. Previously viewed tests are retrospective, not fresh independent confirmation.', 'threshold':selected,'crop_score':MIN_CROP_SCORE,'margin':MIN_MARGIN,'validation_scan':scan,'datasets':{k:{'csv_sha256':hashlib.sha256(Path(p).read_bytes()).hexdigest(),'old':measure(read(p),.5,True),'new':measure(read(p),selected)} for k,p in zip(['validation','internal_test','external_rice','external_tomato'],paths)}}
if __name__=='__main__':
    if len(sys.argv)!=5:raise SystemExit(__doc__)
    print(json.dumps(run(sys.argv[1:]),indent=2))
