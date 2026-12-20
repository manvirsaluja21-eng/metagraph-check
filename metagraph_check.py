"""Offline Bittensor metagraph snapshot comparison. Python 3.9+.
Run python3 metagraph_check.py --demo or pass before.json after.json.
Export each snapshot from the same Bittensor SDK metagraph m via
json.dump(dict(netuid=int(m.netuid), block=int(m.block), hotkeys=list(m.hotkeys),
               uids=m.uids.tolist(), incentive=m.incentive.tolist()), file)
No keys, signing or network calls required for comparison.
"""
import json, math, sys

def index(s):
    fields = [s[k] for k in ('hotkeys','uids','incentive')]
    if not fields[0] or len(set(map(len, fields))) != 1:
        raise ValueError('Empty or inconsistent snapshot')
    rows = {}
    seen = set()
    for key, uid, score in zip(*fields):
        if not isinstance(key,str) or not key.strip() or key in rows or uid in seen:
            raise ValueError('Missing hotkey or duplicate hotkey/UID')
        if type(uid)!=int or uid<0 or not math.isfinite(score) or not 0<=score<=1:
            raise ValueError('Invalid UID or incentive')
        rows[key]=(uid,score)
        seen.add(uid)
    return rows

def compare(a,b):
    if a['netuid']!=b['netuid'] or a['block']>=b['block']:
        raise ValueError('Need same subnet and increasing blocks')
    old,new=index(a),index(b)
    events=[]
    for key in sorted(old.keys()|new.keys()):
        if key not in old:
            events.append([key,'joined',new[key][0]])
        elif key not in new:
            events.append([key,'left',old[key][0]])
        else:
            u,x=old[key]
            v,y=new[key]
            if u!=v: events.append([key,'UID changed',u,v])
            if x>0 and y<=x*0.5: events.append([key,'incentive fell at least 50%',x,y])
    return events

def demo():
    a=dict(netuid=1,block=100,hotkeys=['A','B'],uids=[0,1],incentive=[.6,.4])
    b=dict(netuid=1,block=110,hotkeys=['C','A'],uids=[0,1],incentive=[.8,.2])
    result=compare(a,b)
    assert [r[1] for r in result]==['UID changed','incentive fell at least 50%','left','joined']
    for bad in [dict(block=100),dict(netuid=2),dict(uids=[1,1]),dict(incentive=[.2])]:
        try: compare(a,{**b,**bad})
        except ValueError: continue
        raise AssertionError(bad)
    return result

if __name__=='__main__':
    if sys.argv[1:]==['--demo']: output=demo()
    elif len(sys.argv)==3:
        from pathlib import Path
        output=compare(*(json.loads(Path(f).read_text()) for f in sys.argv[1:]))
    else: sys.exit(__doc__)
    print(json.dumps(output,indent=2))
