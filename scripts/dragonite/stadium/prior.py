"""Replay the last delivered D6 at its compiled scale for matched-camera review."""
from review import *

def previous(folder):
    d=OUT/'D6'
    if not (d/'index.html').exists() or folder==d:return None
    assert read(d/'build.json')['sha256']==sha(next(d.glob('*.z64')))
    cfg=json.loads((d/'index.html').read_text('utf8').split('const cfg=',1)[1].split(', draw=study(cfg)',1)[0])
    old=cfg['actors'][0]
    size=read(d/'size.json')['DRAGONITE']['scale']
    old['mesh']['scale']=size
    return dict(actors=[old],spell=cfg['spell'],
                origins={s:(np.array(v)*size).tolist() for s,v in cfg['origins'].items()})
