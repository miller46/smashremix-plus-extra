"""Reconstruct only packed vertices, UVs and animation tracks for offline review."""
import json
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from source import ROOT, WORK, BASE, PKG, SCALE, sha
from expressions import BEATS, FACES, expression
from review import (render, read, encode, floats, decode_tracks, with_parent,
                    worlds, PROFILE, MIXED, body_scripts, serialize_tracks, RASTER)
from scripts.scorpion.source_contract import display_triangles


def geometry(out,variant=None):
    raw=(PKG/'character.bin').read_bytes()
    report=read(out/'model.json')
    assert sha(PKG/'character.bin')==report['character_sha256']
    atlas=[dict(w=1,h=1,rgb=encode(bytes([255]*3)))]
    indices={}
    for tex in report['textures']:
        p=tex['offset']
        tile=np.frombuffer(raw,dtype='>u2',count=tex['bytes']//2,offset=p)
        rgb=np.stack([((tile>>i)&31)*255//31 for i in (11,6,1)],axis=1).astype('u1')
        indices[p]=len(atlas)
        atlas.append(dict(w=tex['width'],h=tex['height'],rgb=encode(rgb.tobytes())))
    vs,ids,cs,ms=[],{},[],[]
    # Unused review slots carry the alternate head display lists.
    extra=report.get('faces',{})
    for key in [*extra]+([variant] if variant else []):
        replacement=extra[key] if key in extra else report['costumes'][key]
        for source,offset in replacement['tiles'].items():
            i=indices[int(source)]
            old=atlas[i]
            tile=np.frombuffer(raw,dtype='>u2',count=old['w']*old['h'],offset=offset)
            rgb=np.stack([((tile>>q)&31)*255//31 for q in (11,6,1)],axis=1).astype('u1')
            indices[offset]=len(atlas)
            atlas.append(dict(w=old['w'],h=old['h'],rgb=encode(rgb.tobytes())))
        if key in extra:
            report['display_offsets'][str(FACES[key][0])]=replacement['displays']['8']
        else:
            report['display_offsets'].update(replacement['displays'])
    for joint,start in report['display_offsets'].items():
        for detail in (() if variant or int(joint) in (4,5,10,*(v[0] for v in FACES.values())) else ('high_offset','low_offset')):
            ptr=PROFILE['descriptor'][detail]+int(joint)*44+4
            assert (struct.unpack_from('>I',raw,ptr)[0]&65535)*4==start
        mat=0
        faces=iter(display_triangles(raw,start))
        for p in range(start,len(raw),8):
            a,b=struct.unpack_from('>II',raw,p)
            if a>>24==0xDF: break
            if a>>24==0xFD: mat=indices[(b&65535)*4]
            if a==0xd7000000: mat=0
            if a>>24!=5: continue
            ms.append(mat)
            for x,y,z,_,s,t,r,g,b,_ in next(faces):
                key=(int(joint),x,y,z)
                if key not in ids:
                    ids[key]=len(vs)
                    vs.append(key)
                cs.extend((ids[key],s/32,t/32,r,g,b))
    assert len(ms)==report['triangles']+len(extra)*sum(t['joint']==8 for t in report['packed_triangles'])
    return dict(verts=floats(vs),corners=floats(cs),material=encode(bytes(ms)),atlas=atlas,scale=SCALE)


def gallery(out):
    mesh=geometry(out)
    clips={}
    raw_matrices={}
    bindings=read(PKG/'animation_sources.json')
    for slot,b in bindings.items():
        data=(out/(b['action']+'.body')).read_bytes()
        native=data
        if slot in MIXED:
            parts=body_scripts(data)
            native=serialize_tracks({0:(BASE/'roots'/(slot+'.bin')).read_bytes(),**{i+1:parts[i] for i in range(25)}},26)
        assert native==(PKG/'animations'/(slot+'.bin')).read_bytes()
        tr=decode_tracks(data,26)
        n=b['duration_ticks']+1
        assert all(t.duration==n-1 and t.loop==b['loop'] for t in tr.values())
        pose=with_parent(slot,np.array([worlds(tr,t,PROFILE)[:25] for t in range(n)]))
        raw_matrices[slot]=pose[:,:,:3].copy()
        if 'DSP_AIR' in bindings:
            for tick,frame in enumerate(pose):
                tin=slot.startswith('DSP') and 6<=tick<29
                gas=slot.startswith('USP') and 5<=tick<20
                club=slot.startswith('NSP') and tick<30
                shout=tin or gas or club or slot=='TAUNT'
                grin=slot.startswith('DSP') and 29<=tick<54
                face='Shout' if shout else 'Grin' if grin else None
                if slot in BEATS: face=expression(BEATS[slot][1:],tick)
                for name,(j,_) in FACES.items():
                    frame[j]=frame[8] if name==face else 0
                if face: frame[8]=0
                if not tin: frame[10]=0
                if not gas: frame[5]=0
                if not club: frame[4]=0
        if slot=='MENU_WAIT': first=floats(pose[0,:,:3])
        clips[slot]=dict(n=n,world=floats(pose[:,:,:3]),loop=b['loop'])
    np.savez_compressed(out/'joints.npz',**raw_matrices)
    # First fitted pose, one frame of 25 packed 3x4 transforms.
    clips={'REST':dict(world=first,n=1),**clips}
    return dict(name=out.name,mesh=mesh,clips=clips)


def sheet(actors,rows,path,columns=4,w=308,h=323,scale=.331,clearance=0):
    from math import ceil
    pics=render(dict(actors=actors,width=w,height=h,ground=h-27-clearance,scale=scale,studio=True),rows)
    plate=Image.new('RGB',(w*columns,h*ceil(len(rows)/columns)),'#151e2b')
    for k,(pic,(i,slot,t,angle)) in enumerate(zip(pics,rows)):
        ImageDraw.Draw(pic).text((10,h-23),f'{actors[i]["name"]}   {slot}   {t}',font=ImageFont.truetype('arial.ttf',14))
        plate.paste(pic,(w*(k%columns),h*(k//columns)))
    plate.save(path)


def art(actor,out):
    im,=render(dict(actors=[actor],width=550,height=800,scale=.9,ground=765,studio=False),[(0,'MENU_WAIT',0,-6)])
    px=np.array(im).astype(int)
    px[(px[:,:,2]-px[:,:,0]==22)&(px[:,:,1]-px[:,:,0]==9),3]=0
    face=Image.fromarray(px.astype('u1')).crop((82,286,468,672))
    face.save(out/'face.png')
    icon=face.resize((8,10),Image.Resampling.LANCZOS)
    mask=icon.getchannel('A').point(lambda a:255 if a>=100 else 0)
    icon=icon.convert('RGB').quantize(colors=12).convert('RGBA')
    icon.putalpha(mask)
    icon.save(PKG/'stock_icon_0.png')
    portrait=face.resize((32,32),Image.Resampling.LANCZOS)
    portrait.save(PKG/'portrait.png')
    flash=Image.new('RGBA',(32,32),'white')
    flash.putalpha(portrait.getchannel('A'))
    flash.save(PKG/'portrait_flash.png')
    hud=Image.new('RGBA',(30,20))
    hud.paste(face.resize((20,20),Image.Resampling.LANCZOS),(5,0))
    hud.save(PKG/'hud.png')


def continuity(actor,out):
    """Locate the fastest wrist changes, floor crossings and unblended joins."""
    import base64
    from source import write
    def unpack(row,cols):
        return np.frombuffer(base64.b64decode(row),'<f4').reshape(-1,*cols)
    mesh=unpack(actor['mesh']['verts'],(4,))
    with np.load(out/'joints.npz') as raw:
        clips=dict(raw)
    result={}
    links={}
    for k,m in clips.items():
        assert np.isfinite(m).all()
        wrists=m[:,:,:,3][:,[6,12]]*SCALE
        peak=np.linalg.norm(np.diff(wrists,axis=0),axis=-1).max(axis=1)
        feet=[]
        for j in (19,24):
            v=mesh[mesh[:,0]==j,1:]
            feet.append((m[:,j,1,:3]@v.T+m[:,j,1,3:]).min(axis=1)*SCALE)
        lo=np.minimum(*feet)
        result[k]=dict(frames=len(m),wrist_speed=round(float(peak.max()),1),
                       peak_tick=int(peak.argmax()+1),low=round(float(lo.min()),1),
                       high=round(float(lo.max()),1))
        if actor['clips'][k]['loop']:
            result[k]['closure']=float(np.linalg.norm(m[-1]-m[0],axis=(1,2)).max())
    for a,b,t in [('IDLE','DASH',-1),('DASH','RUN',16),('RUN','RUN_BRAKE',-1),
                  ('CROUCH','CROUCH_IDLE',-1),('CROUCH_IDLE','CROUCH_END',-1),
                  ('JUMP_SQUAT','JUMP_F',-1),('AIR_JUMP_F','FALL_AERIAL',-1),
                  ('ENTRY_START','ENTRY_END',-1),('ENTRY_END','IDLE',-1),
                  ('JAB_1','JAB_2',12),('GRAB','GRAB_PULL',7),
                  ('GRAB_PULL','THROW_F',-1),('GRAB_PULL','THROW_B',-1),
                  ('USP_AIR','FALL_SPECIAL',-1),('LANDING_SPECIAL','IDLE',-1)]:
        if a not in clips or b not in clips: continue
        links[a+' > '+b]=round(float(np.linalg.norm(clips[a][t,:,:,3]-clips[b][0,:,:,3],axis=1).max()*SCALE),2)
    write(out/'continuity.json',dict(clips=result,raw_joint_gap=links))


def preview(out):
    actor=gallery(out)
    continuity(actor,out)
    (out/'actor.json').write_text(json.dumps(actor,separators=(',',':')))
    source=read(WORK/'source.json') if (WORK/'source.json').exists() else actor
    sheet([source,actor],[(k,'MENU_WAIT' if k else 'REST',0,a) for k in range(2) for a in (0,-90)]+[
           (1,s,t,a) for s,t,a in [('MENU_WAIT',0,-15),('IDLE',0,-90),('WALK_FAST',6,-90),('CROUCH_IDLE',0,-90)]],out/'fit.png')
    if not (out/'candidate/build.json').exists(): art(actor,out)
    if 'costumes' in read(out/'model.json'):
        from costumes import COLORS
        lineup=[]
        for i,(name,tint) in enumerate(COLORS.items()):
            lineup.append(dict(name=name,mesh=geometry(out,name),clips={'MENU_WAIT':actor['clips']['MENU_WAIT']}))
            icon=Image.open(PKG/'stock_icon_0.png').copy()
            ImageDraw.Draw(icon).line((1,9,6,9),fill=tint or (110,91,136))
            if not (out/'candidate/build.json').exists(): icon.save(PKG/f'stock_icon_{i}.png')
        sheet(lineup,[(k,'MENU_WAIT',0,-24) for k in range(4)],out/'lineup.png',4,205,226,.25)
    if (ROOT/'scripts/cartman/view.html').exists():
        from scripts.cartman.viewer import generate
        generate(out,actor)
    print(out/'fit.png',flush=True)
