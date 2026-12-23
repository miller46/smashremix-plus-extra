"""Build a local cue sheet for the results and taunt recordings."""
from score import *
import base64, json, sys
sys.path.insert(0,str(HERE.parent/'ground'))
import stage, check

def page(folder):
    actor=check.read(OUT.parent/'fury/actor.json')
    actor['frames']={}
    rows=[]
    for slot in ('WIN_1','WIN_2','WIN_3','TAUNT'):
        cue=CUES[slot]
        for i,m in enumerate(check.decode(slot)):
            actor['frames'][slot+str(i)]=m.round(6).tolist()
        rows.append(dict(slot=slot,end=i,start=cue['frame'],voice=cue['voice']))
    assert (folder/'Achilleas.wav').read_bytes()==(PREVIOUS/'A08/Achilleas.wav').read_bytes()
    page=(HERE/'index.html').read_text(encoding='utf-8-sig')
    page=page.replace('/*DRAW*/',(HERE.parent/'study/draw.js').read_text())
    page=page.replace('/*DATA*/',json.dumps([actor,rows],separators=(',',':')))
    page=page.replace('/*ANNOUNCER*/',base64.b64encode((folder/'Achilleas.wav').read_bytes()).decode())
    (folder/'index.html').write_text(page,encoding='utf8')

if __name__=='__main__':
    page(OUT/sys.argv[1])
