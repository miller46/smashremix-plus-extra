"""Rotate the native thrown pose around the moving palm on the hidden root.
Body keys remain separately reproducible from the unmodified rig.
"""
from scripts.drmundo.grapple.clinic import *
from scripts.drmundo.ground.rounds import keys
from scripts.blitz_humanoid.animation import encode_track,decode_tracks,pack_pose

def carry_angle(s,t):
    path=[(0,0.),(6,.05),(14,.09),(20,-.56),(24,-.77)] if s=='THROW_F' else [
        (0,0.),(9,.07),(14,-.04),(17,-.85),(19,-1.56),(22,-2.7),(27,-2.9)]
    return keys(t,*[(i,dict(x=x)) for i,x in path])['x']

def attach(s,data):
    tracks=decode_tracks(data,26)
    n=GRABS[s]['duration']
    assert set(tracks)==set(range(26)) and data[100:102]==b'\xff\xff'
    offset=4*int.from_bytes(data[102:104],'big')
    assert offset>max(4*int.from_bytes(data[i:i+2],'big') for i in range(2,100,4))
    roll=encode_track([pack_pose((-carry_angle(s,t),0,0,0,0,0,1,1,1)) for t in range(n+1)],loop=False)
    return data[:offset]+roll

def install(meta,bind,version):
    record=meta['grapple']
    record.update(version=version,bodies={},actions=SLOTS,base_manifest=digest(SRC/'source-manifest.json'))
    for s in ('THROW_F','THROW_B'):
        path=PKG/'animations'/(s+'.bin')
        data=path.read_bytes()
        record['bodies'][s]=data.hex()
        path.write_bytes(attach(s,data))
        meta['animations'][s]['sha256']=digest(path)
        meta['animations'][s]['packed_bytes']=path.stat().st_size
    from scripts.drmundo.grapple.hold import write_hold,cues
    write_hold(meta)
    cues(meta)
    bind['gameplay']['custom_action_overrides']['Grab/Pull/ForwardThrow/BackThrow']=(
        'Left-palm grab and pull. A8 retains the pull and plays the inspection on head and right arm. '
        'Forward shove and overhead sling use joint 29 for orientation and left 10 for the grip. '
        'Native timer, input, damage and release preserved.')
    record['provenance']='M08 supersedes historical grab pose and orientation reports. Grab geometry and rates retained. Hold is compiled into DrMundoGrabs.asm.'
