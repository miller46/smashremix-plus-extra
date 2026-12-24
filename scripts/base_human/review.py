"""Inspect the reopened scene and the exported F3DEX2 mesh on the decoded motion."""
import base64
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

import numpy as np
from PIL import Image

from seed import BASE,ROOT,MIXED
sys.path.insert(0,str(ROOT))
from scripts.scorpion.audit_specials import worlds,matrix,transform
from scripts.scorpion.source_contract import display_triangles
from scripts.blitz_humanoid.animation import decode_tracks,serialize_tracks
from scripts.scorpion.air_layout import body_scripts

RASTER = ROOT/'scripts/ninja_rebuild/raster.js'
PROFILE = json.loads((BASE/'profile.json').read_bytes())


def read(path):
    return json.loads(path.read_bytes())


def encode(data):
    return base64.b64encode(data).decode()


def floats(data):
    return encode(np.array(data,dtype='<f4').tobytes())


def mesh(out, name, source=False):
    p = out/'fighters'/name
    raw = (p/'character.bin').read_bytes()
    report = read(out/(name+'.json'))
    texture, = report['textures']
    tile = np.frombuffer(raw,dtype='>u2',count=256,offset=texture['offset'])
    rgb = np.stack([((tile>>i)&31)*255//31 for i in (11,6,1)],axis=1).astype('u1')
    atlas = [dict(w=1,h=1,rgb=encode(bytes([255]*3))),dict(w=16,h=16,rgb=encode(rgb.tobytes()))]
    verts,ids,corners,material = [],{},[],[]
    def append(j,points):
        material.append(int(any(v[4] or v[5] for v in points)))
        for v in points:
            k = (j,*v[:3])
            if k not in ids:
                ids[k] = len(verts)
                verts.append(k)
            corners.extend((ids[k],v[4]/32,v[5]/32,*v[6:9]))
    if source:
        for row in read(out/(name+'-source.json')):
            append(row['joint'],[(*pos,0,512*u,512*(1-v),*row['color'])
                   for pos,(u,v) in zip(row['vertices'],row.get('uv',[(0,1)]*3))])
    else:
        for key,off in report['display_offsets'].items():
            j = int(key)
            for lod in ('high_offset','low_offset'):
                ptr = PROFILE['descriptor'][lod]+j*44+4
                assert (struct.unpack_from('>I',raw,ptr)[0]&65535)*4==off
            for tri in display_triangles(raw,off):
                append(j,tri)
        assert len(material)==report['triangles']
    return dict(verts=floats(verts),corners=floats(corners),material=encode(bytes(material)),atlas=atlas,
                scale=read(p/'person.json')['scale']),np.array(verts)


def motion(out,name,slot,entry):
    packed = (out/'fighters'/name/'animations'/(slot+'.bin')).read_bytes()
    body = (out/'shared'/(entry['action']+'.body')).read_bytes()
    if slot in MIXED:
        parts = body_scripts(body)
        root = (BASE/'roots'/(slot+'.bin')).read_bytes()
        assert packed==serialize_tracks({0:root,**{i+1:parts[i] for i in range(25)}},26)
    else:
        assert packed==body
    tracks = decode_tracks(body,26)
    assert all(t.duration==entry['duration_ticks'] and t.loop==entry['loop'] for t in tracks.values())
    frames = np.array([worlds(tracks,t,PROFILE)[:25] for t in range(entry['duration_ticks']+1)])
    return with_parent(slot,frames)[:,:,:3,:]


def with_parent(slot,frames):
    if slot in ('JUMP_B','AIR_JUMP_B'):
        from roots import root_values
        parent = np.array([matrix(row) for row in root_values(slot,len(frames))])
        return parent[:,None] @ frames
    return frames


def bind():
    result = []
    for j in PROFILE['joints']:
        b = j['bind_local']
        m = matrix(b['rotation_radians']+b['translation']+b['scale'])
        result.append(m if j['parent'] is None else result[j['parent']]@m)
    return np.array(result)[None,:25,:3]


def render(meta,frames):
    data = json.dumps(meta,separators=(',',':'))+'\n'+json.dumps(frames)
    raw = subprocess.check_output(['node',str(RASTER)],input=data.encode())
    w,h = meta['width'],meta['height']
    n = w*h*4
    assert len(raw)==n*len(frames)
    # Dark trousers and hair get lost on the default navy, especially in profile.
    if meta.get('studio',True):
        px = np.frombuffer(raw,dtype=np.uint8).reshape(-1,4).copy()
        mask = ((px[:,2]-px[:,0])==22)&((px[:,1]-px[:,0])==9)&(px[:,0]<=78)
        px[mask,:3] += 49
        raw = px.tobytes()
    return [Image.frombytes('RGBA',(w,h),raw[i:i+n]) for i in range(0,len(raw),n)]


def sheet(path,meta,rows,width=314,height=365,scale=.35):
    sub = dict(meta,width=width,height=height,scale=scale,ground=height-24)
    frames = [(i,s,t,a) for s,t,a in rows for i in range(3)]
    rendered = render(sub,frames)
    img = Image.new('RGB',(3*width,len(rows)*height))
    for k,f in enumerate(rendered):
        img.paste(f,(k%3*width,k//3*height))
    img.save(path)
    return rendered


def portraits(out,meta):
    sub = dict(meta,studio=False,width=420,height=460,ground=440,scale=.47)
    items = render(sub,[(k,'MENU_WAIT',0,-12) for k in range(3)])
    for k,im in enumerate(items):
        actor = meta['actors'][k]
        name = actor['name']
        path = out/'fighters'/name
        height = 440-.47*actor['mesh']['scale']*606
        radius = (54,69,50)[k]
        tile = im.crop((210-radius,int(height)-radius,210+radius,int(height)+radius))
        # Clear the dark studio backdrop before shrinking for the HUD.
        px = np.array(tile)
        mask = (px[:,:,2].astype(int)-px[:,:,0]==22)&(px[:,:,1].astype(int)-px[:,:,0]==9)
        px[mask,3] = 0
        cut = Image.fromarray(px)
        for file,size in [('portrait',(32,32)),('portrait_flash',(32,32))]:
            cut.resize(size,Image.Resampling.LANCZOS).save(path/(file+'.png'))
        icon = cut.resize((8,10), Image.Resampling.LANCZOS)
        mask = icon.getchannel('A').point(lambda a:255 if a>=115 else 0)
        icon = icon.convert('RGB').quantize(colors=12).convert('RGBA')
        icon.putalpha(mask)
        icon.save(path/'stock_icon_0.png')
        hud = Image.new('RGBA',(30,20))
        hud.paste(cut.resize((20,20),Image.Resampling.LANCZOS),(5,0))
        hud.save(path/'hud.png')


def main(out,full):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    people = read(BASE/'people.json')
    actors,cache,report = [],{},{}
    for name in people:
        model,vs = mesh(out,name)
        clips = dict(REST=dict(world=floats(bind()),n=1))
        p = out/'fighters'/name
        report[name] = {}
        for slot,entry in read(p/'animation_sources.json').items():
            if not full and slot not in ('IDLE','MENU_WAIT','CROUCH_IDLE','FTILT','JAB_1','GRAB','TAUNT','RUN','FALL','THROW_F'):
                continue
            key = entry['action']
            if key not in cache:
                cache[key] = motion(out,name,slot,entry)
            else:
                assert (p/'animations'/(slot+'.bin')).read_bytes()==(out/'shared'/(key+'.bin')).read_bytes()
            m = cache[key]
            clips[slot] = dict(world=floats(m),n=len(m),loop=entry['loop'])
            soles = []
            for j in (19,24):
                points = vs[vs[:,0]==j,1:]
                y = m[:,j,1,:3]@points.T+m[:,j,1,3,None]
                soles.append(y.min(axis=1))
            floor = np.minimum(*soles)*model['scale']
            report[name][slot] = dict(sole_min=round(float(floor.min()),2),sole_max=round(float(floor.max()),2))
        actors.append(dict(name=name,mesh=model,clips=clips))
    meta = dict(actors=actors)
    src = dict(actors=[dict(a,mesh=mesh(out,a['name'],True)[0],clips={'REST':a['clips']['REST']}) for a in actors])
    sheet(out/'source.png',src,[('REST',0,0),('REST',0,-90)])
    sheet(out/'fitted.png',meta,[('REST',0,0),('REST',0,-90)])
    sheet(out/'lineup.png',meta,[('MENU_WAIT',0,-10),('IDLE',0,-90)])
    sheet(out/'contact.png',meta,[('CROUCH_IDLE',0,-90),('JAB_1',5,-90),('FTILT',11,-90),('GRAB',8,-90)])
    if not full:
        portraits(out,meta)
    (out/'motion-checks.json').write_text(json.dumps(report,indent=2))
    if full:
        from viewer import publish
        publish(out,meta,full)
    print('Decoded',len(cache),'actions and both detail levels for',list(people))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2] if len(sys.argv)>2 else None)
