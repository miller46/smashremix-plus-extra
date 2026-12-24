"""Measure visible joins and screen the arms against each fitted torso.

Checks always refer to the packed poses in the self-contained viewer. The
coat test is an approximation using elliptical sections of the authored mesh.
It highlights deep intrusions for visual review, not skin-surface contact.
"""
import base64
import json
import os
from pathlib import Path
import sys

import numpy as np
from review import read


def joins(clips,bindings,visible,scale):
    edges = [('DASH','RUN'),('RUN','RUN_BRAKE'),('RUN','DASH_ATTACK'),('RUN','RUN_TURN'),
             ('RUN_TURN','RUN'),('CROUCH','CROUCH_IDLE'),('CROUCH_IDLE','CROUCH_END'),
             ('CROUCH_END','IDLE'),('MENU_WAIT','MENU_SELECTED'),('ENTRY_START','ENTRY_END'),
             ('ENTRY_END','IDLE'),('GRAB_PULL','THROW_F'),('GRAB_PULL','THROW_B'),
             ('JUMP_B','FALL'),('JUMP_F','FALL'),('AIR_JUMP_F','FALL_AERIAL'),
             ('AIR_JUMP_B','FALL_AERIAL'),('FALL','AIR_JUMP_F'),('FALL','AIR_JUMP_B')]
    ready = {'TAUNT','JAB_1','JAB_2','FTILT','FTILT_HIGH','FTILT_LOW','UTILT','DTILT','FSMASH',
             'USMASH','DSMASH','THROW_F','THROW_B','GRAB','DASH_ATTACK','TURN','RUN_BRAKE'}
    edges += [(k,'IDLE') for k in clips if k.startswith('LANDING_') or k in ready]
    for air in ('NAIR','FAIR','BAIR','UAIR','DAIR'):
        edges += [('FALL',air),(air,'FALL_AERIAL')]
    edges += [(k,k) for k,v in bindings.items() if v['loop']]
    edges += [('JAB_1','JAB_2',12),('GRAB','GRAB_PULL',7),('JUMP_SQUAT','JUMP_F',4),('JUMP_SQUAT','JUMP_B',4)]
    report = {}
    for x,y,*cut in edges:
        tick = cut[0] if cut else -1
        diff = (clips[x][tick]-clips[y][0])[visible,:3,3]
        gap = float(np.linalg.norm(diff,axis=-1).max()*scale)
        report[x+' -> '+y] = round(gap,4)
        if x==y:
            assert gap<.01,(x,gap)
    return report


def clearance(verts,person,clips):
    # See body.Model.torso. Approximate each horizontal ring at 96% radius
    # to allow for polygon facets. Leave the shoulder seam out of the test.
    b,w = person['build'],person['waist']
    levels = [-72,-58,-39,12,67,99,117]
    result = {}
    for slot,m in clips.items():
        worst = {}
        for j in (6,12,5,11,4,10):
            local = verts[verts[:,0]==j,1:]
            if j in (4,10):
                local = local[local[:,0]>63]
            points = (m[:,j,:,:3]@local.T).transpose((0,2,1))+m[:,j,None,:,3]
            x,y,z = ((points-m[:,2,None,:,3])@m[:,2,:,:3]).transpose(2,0,1)
            mid = np.interp(y,levels,[-9,-8,-5+(w-1)*28,-4+(w-1)*56,-12,-19,-19])
            wx = np.interp(y,levels,[79*w,84*w,86*w,87*w,99*b,101*b,53*b])
            wz = np.interp(y,levels,[58*w,62*w,64*w,64*w,61*b,54*b,36*b])
            depth = np.maximum.reduce([-72-y,y-117,(np.hypot(x/wx,(z-mid)/wz)-.96)*wz])
            kind = 'hand' if j in (6,12) else 'sleeve'
            if kind not in worst or depth.min()<worst[kind]['distance']:
                worst[kind] = dict(distance=round(float(depth.min()),3),joint=j,tick=int(depth.min(1).argmin()))
        result[slot] = worst
    return result


def check(dest):
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    page = (dest/'index.html').read_text(encoding='utf8')
    p = json.loads(page.split('const p=',1)[1].split(';\nconst get=id=>',1)[0])
    assert p['build']==read(dest/'build.json')
    seams,fit = {},{}
    for a in p['actors']:
        name = a['name']
        fighter = dest.parent/'fighters'/name
        bindings = read(fighter/'animation_sources.json')
        visible = read(dest.parent/(name+'.json'))['joints_with_geometry']
        actor = read(fighter/'person.json')
        verts = np.frombuffer(base64.b64decode(a['mesh']['verts']),'<f4').reshape(-1,4)
        clips = {k:np.frombuffer(base64.b64decode(p['bodies'][v]['world']),'<f4').reshape(-1,25,3,4)
                 for k,v in a['clips'].items() if k!='REST'}
        assert set(clips)==set(bindings)
        seams[name] = joins(clips,bindings,visible,actor['scale'])
        fit[name] = clearance(verts,actor,clips)
        issues = [k for k,v in fit[name].items() if v['hand']['distance']<-7 or v['sleeve']['distance']<-24]
        print(name,len(seams[name]),'joins, largest gap',max(seams[name].values()),'review arm contact',issues)
    for file,report in [('junctions',seams),('arm-clearance',fit)]:
        (dest/(file+'.json')).write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    check(Path(sys.argv[1]))
