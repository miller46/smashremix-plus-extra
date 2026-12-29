"""Reconstruct only packed vertices, UVs and animation tracks for offline review."""
import json
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from source import ROOT, WORK, BASE, PKG, SCALE, sha
from review import (render, read, encode, floats, bind, decode_tracks, with_parent,
                    worlds, PROFILE, MIXED, body_scripts, serialize_tracks, RASTER)
from scripts.scorpion.source_contract import display_triangles


def geometry(out,variant=None,clap=0):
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
        if tex.get('alpha'):
            atlas[-1]['mask']=encode((tile&1).astype('u1').tobytes())
    vs,ids,cs,ms=[],{},[],[]
    if variant:
        replacement=report['costumes'][variant]
        for source,offset in replacement['tiles'].items():
            i=indices[int(source)]
            old=atlas[i]
            tile=np.frombuffer(raw,dtype='>u2',count=old['w']*old['h'],offset=offset)
            rgb=np.stack([((tile>>q)&31)*255//31 for q in (11,6,1)],axis=1).astype('u1')
            indices[offset]=len(atlas)
            atlas.append(dict(w=old['w'],h=old['h'],rgb=encode(rgb.tobytes())))
        report['display_offsets'].update(replacement['displays'])
    if clap:
        report['display_offsets'].update(report['clap'][clap])
    for joint,start in report['display_offsets'].items():
        for detail in (() if variant or clap else ('high_offset','low_offset')):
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
    assert len(ms)==report['triangles']+2*bool(clap)
    return dict(verts=floats(vs),corners=floats(cs),material=encode(bytes(ms)),atlas=atlas,scale=SCALE)


def gallery(out):
    mesh=geometry(out)
    clips={'REST':dict(world=floats(bind()),n=1)}
    for slot,b in read(PKG/'animation_sources.json').items():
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
        clips[slot]=dict(n=n,world=floats(pose[:,:,:3]),loop=b['loop'])
    actor=dict(name=out.name,mesh=mesh,clips=clips)
    if 'clap' in read(out/'model.json'):
        m=read(PKG/'animation_sources.json')['NSP_GROUND']['markers']
        actor.update(palms=[geometry(out,clap=i) for i in (1,2)],window=[m['CALL'],m['CLOSE']])
    return actor


def raster(out):
    # Extend the local preview only. The shared viewer assumes opaque meshes.
    import review
    src=RASTER.read_text(encoding='utf8')
    for marker,extra in [
        ('for(const actor of p.actors) {', '''for(const actor of [...p.actors]) {
        if(actor.palms){
            actor.open=p.actors.length;
            for(const mesh of actor.palms) p.actors.push({mesh,clips:{}});
        }
    }
    for(const actor of p.actors) {'''),
        ('const actor=p.actors[id],g=actor.mesh,clip=actor.clips[slot];','''const owner=p.actors[id];
        if(owner.palms && slot.startsWith('NSP_') && tick>=owner.window[0] && tick<owner.window[1])
            id=owner.open+Number(angle>0);
        const actor=p.actors[id],g=actor.mesh,clip=owner.clips[slot];'''),
        ('tile.rgb=bytes(tile.rgb);','{ tile.rgb=bytes(tile.rgb); if(tile.mask)tile.mask=bytes(tile.mask); }'),
        ('buf[at]=z;', '''if(tile.mask) {
                        const sx=Math.min(tw-1,Math.max(0,Math.floor(u*tri[i+1]+v*tri[i+7]+r*tri[i+13])));
                        const sy=Math.min(th-1,Math.max(0,Math.floor(u*tri[i+2]+v*tri[i+8]+r*tri[i+14])));
                        if(!tile.mask[sy*tw+sx])continue;
                    }
                    buf[at]=z;''')]:
        assert src.count(marker)==1
        src=src.replace(marker,extra)
    review.RASTER=out/'raster.js'
    review.RASTER.write_text(src,encoding='utf8')
    return src


def sheet(actors,rows,path,columns=4,w=308,h=323,scale=.331):
    from math import ceil
    pics=render(dict(actors=actors,width=w,height=h,ground=h-27,scale=scale,studio=True),rows)
    plate=Image.new('RGB',(w*columns,h*ceil(len(rows)/columns)),'#151e2b')
    for k,(pic,(i,slot,t,angle)) in enumerate(zip(pics,rows)):
        ImageDraw.Draw(pic).text((10,h-23),f'{actors[i]["name"]}   {slot}   {t}',font=ImageFont.truetype('arial.ttf',14))
        plate.paste(pic,(w*(k%columns),h*(k//columns)))
    plate.save(path)


def art(actor,out):
    im,=render(dict(actors=[actor],width=550,height=800,scale=.9,ground=765,studio=False),[(0,'REST',0,-24)])
    px=np.array(im).astype(int)
    px[(px[:,:,2]-px[:,:,0]==22)&(px[:,:,1]-px[:,:,0]==9),3]=0
    face=Image.fromarray(px.astype('u1')).crop((217,41,365,189))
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
    clips={k:unpack(v['world'],(25,3,4)) for k,v in actor['clips'].items() if k!='REST'}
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
    raster(out)
    actor=gallery(out)
    continuity(actor,out)
    (out/'actor.json').write_text(json.dumps(actor,separators=(',',':')))
    source=read(WORK/'source.json') if (WORK/'source.json').exists() else actor
    sheet([source,actor],[(k,'REST',0,a) for k in range(2) for a in (0,-90)]+[
           (1,s,t,a) for s,t,a in [('MENU_WAIT',0,-15),('IDLE',0,-90),('WALK_FAST',6,-90),('CROUCH_IDLE',0,-90)]],out/'fit.png')
    art(actor,out)
    if 'costumes' in read(out/'model.json'):
        from costumes import COLORS
        lineup=[]
        for i,(name,tint) in enumerate(COLORS.items()):
            lineup.append(dict(name=name,mesh=geometry(out,name),clips={'MENU_WAIT':actor['clips']['MENU_WAIT']}))
            icon=Image.open(PKG/'stock_icon_0.png').copy()
            ImageDraw.Draw(icon).line((1,9,6,9),fill=tint or (110,91,136))
            icon.save(PKG/f'stock_icon_{i}.png')
        sheet(lineup,[(k,'MENU_WAIT',0,-24) for k in range(4)],out/'lineup.png',4,205,226,.25)
    if (ROOT/'scripts/hulk/view.html').exists():
        from viewer_hulk import generate
        generate(out,actor)
    print(out/'fit.png',flush=True)
