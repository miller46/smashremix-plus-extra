"""Native F3DEX2 / FigaTree review, separate from gameplay."""
import sys
import os
import json
import struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from source import ROOT, PKG, WORK, BASE, STOCK, NAME, sha, write, read_obj
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human')]
from review import render, motion, bind, floats, encode, read, RASTER
from scripts.scorpion.source_contract import display_triangles

SCALE=.98


def meta_mesh(rows,atlas):
    vs,faces,mats=[],[],[]
    for j,tri,mat in rows:
        mats.append(mat)
        for x,y,z,_,s,t,r,g,b,_ in tri:
            faces.extend((len(vs),s/32,t/32,r,g,b))
            vs.append((j,x,y,z))
    return dict(verts=floats(vs),corners=floats(faces),material=encode(bytes(mats)),
                atlas=atlas,scale=SCALE)


def source():
    tiles,indices,rows=[],{},[]
    for _,path,v,u in read_obj():
        if path not in indices:
            im=Image.open(path).convert('RGB')
            indices[path]=len(tiles)
            tiles.append(dict(w=im.width,h=im.height,rgb=encode(im.tobytes())))
        k=indices[path]
        rows.append((0,[(320*(x-.17),320*y,320*z,0,s*tiles[k]['w']*32,(1-t)*tiles[k]['h']*32,255,255,255,255)
                        for (x,y,z),(s,t) in zip(v,u)],k))
    return dict(name='Source',mesh=meta_mesh(rows,tiles),
                clips={'REST':dict(n=1,world=floats(np.tile(np.eye(4)[:3],(25,1,1))))})


def fitted(out,costume=0):
    raw=(PKG/'character.bin').read_bytes()
    report=read(out/'model.json')
    assert sha(PKG/'character.bin')==report['character_sha256']
    atlas=[dict(w=1,h=1,rgb=encode(bytes([255]*3)))]
    indices={}
    pages={} if not costume else report['tinted_pages'][costume]
    for tex in report['textures']:
      for p in {tex['offset'],pages.get(str(tex['offset']),tex['offset'])}:
        tile=np.frombuffer(raw,dtype='>u2',count=tex['bytes']//2,offset=p)
        rgb=np.stack([((tile>>i)&31)*255//31 for i in (11,6,1)],axis=1).astype('u1')
        indices[p]=len(atlas)
        atlas.append(dict(w=tex['width'],h=tex['height'],rgb=encode(rgb.tobytes())))
    rows=[]
    for joint,start in report['display_offsets'].items():
        if costume:start=report['suits'][costume].get(joint,start)
        mat=0
        faces=iter(display_triangles(raw,start))
        for p in range(start,len(raw),8):
            a,b=struct.unpack_from('>II',raw,p)
            if a>>24==0xDF: break
            if a>>24==0xFD: mat=indices[(b&65535)*4]
            if a==0xd7000000: mat=0
            if a>>24==5: rows.append((int(joint),next(faces),mat))
    assert len(rows)==report['triangles']
    return meta_mesh(rows,atlas)


def gallery(out):
    mesh=fitted(out)
    clips={'REST':dict(world=floats(bind()),n=1)}
    bindings=read(PKG/'animation_sources.json')
    from review import with_parent, worlds, decode_tracks, PROFILE, MIXED, body_scripts, serialize_tracks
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
        clips[slot]=dict(n=n,world=floats(pose[:,:,:3]),loop=b['loop'])
    return dict(name='Jim',mesh=mesh,clips=clips)


def strip(actors,rows,path,columns=4,w=286,h=325,scale=.346,ground=None):
    from math import ceil
    pics=render(dict(actors=actors,width=w,height=h,ground=ground or h-28,scale=scale,studio=False),rows)
    sheet=Image.new('RGB',(w*columns,h*ceil(len(rows)/columns)),'#151e2b')
    for k,(pic,(id,slot,t,angle)) in enumerate(zip(pics,rows)):
        ImageDraw.Draw(pic).text((10,h-23),f'{actors[id]["name"]}   {slot}   {t}',font=ImageFont.truetype('arial.ttf',14))
        sheet.paste(pic,(w*(k%columns),h*(k//columns)))
    sheet.save(path)


def art(actor,out):
    angle=-32
    data=dict(actors=[actor],width=720,height=880,scale=1,ground=844,studio=False)
    im,=render(data,[(0,'REST',0,angle)])
    px=np.array(im).astype(int)
    px[(px[:,:,2]-px[:,:,0]==22)&(px[:,:,1]-px[:,:,0]==9),3]=0
    face=Image.fromarray(px.astype('u1')).crop((248,74,468,294))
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
    for file,size in [('nameplate',(72,16)),('nameplate_singleplayer',(32,12))]:
        label=Image.new('RGBA',(520,68))
        d=ImageDraw.Draw(label)
        d.text((260,32),'EARTHWORM JIM' if size[0]==72 else 'JIM',font=ImageFont.truetype('arialbd.ttf',55),anchor='mm',fill='white',stroke_width=5,stroke_fill='#171428')
        label=label.crop(label.getbbox())
        label.resize(size,Image.Resampling.LANCZOS).save(PKG/(file+'.png'))
    if (PKG/'colors.json').exists():
        for k,color in enumerate(read(PKG/'colors.json').values()):
            pic=icon.copy()
            for x in (2,3,4,5):
                pic.putpixel((x,9),tuple(bytes.fromhex(color))+(255,))
            pic.save(PKG/f'stock_icon_{k}.png')


def publish(out):
    info=read(out/'candidate/build.json')
    actor=read(out/'actor.json')
    prev='J02' if out.name!='J02' else 'J01'
    if not (WORK/prev/'actor.json').exists():prev=out.name
    earlier=read(WORK/prev/'actor.json')
    page=Path(__file__).with_name('viewer.html').read_text(encoding='utf8')
    data=dict(actors=[earlier,actor],width=810,height=470,scale=.457,ground=424,version=out.name,
              hash=info['sha256'],id=info['id'],before=prev)
    page=page.replace('/*raster*/',RASTER.read_text()).replace('/*bundle*/',json.dumps(data,separators=(',',':')))
    (out/'index.html').write_text(page,encoding='utf8')
    script=page.split('<script>')[1].split('</script>')[0]
    import subprocess
    subprocess.run(['node','--check'],input=script.encode(),check=True)
    subprocess.run(['node',str(Path(__file__).with_name('test_viewer.js')),str(out/'index.html')],check=True)
    seq=[('IDLE',24),('NSP_GROUND',18),('IDLE',14),('DSP_GROUND',40),('IDLE',14),('USP_GROUND',42),
         ('FALL_SPECIAL',26),('LANDING_SPECIAL',11),('IDLE',25)]
    frames=[]
    for action,n in seq:
        sub=dict(actors=[dict(actor,clips={action:actor['clips'][action]})],width=534,height=294,scale=.276,ground=254,studio=False)
        shots=render(sub,[(0,action,t,-90) for t in range(0,n,3)])
        for pic in shots:
            ImageDraw.Draw(pic).text((14,273),action.replace('_GROUND','').replace('NSP','B    /    RAY GUN').replace('USP','UP B    /    HELICOPTER').replace('DSP','DOWN B    /    HEAD WHIP').replace('_',' '),fill='#ffe281',font=ImageFont.truetype('arialbd.ttf',13),anchor='lm')
            frames.append(pic)
    frames[0].save(out/'moves.gif',duration=50,loop=0,save_all=True,append_images=frames[1:],optimize=False)


def main(out):
    actor=gallery(out)
    (out/'actor.json').write_text(json.dumps(actor,separators=(',',':')))
    original=source() if any(STOCK.rglob('Earthworm Jim.obj')) else actor
    strip([original,actor],[(k,'REST',0,a) for k in range(2) for a in (0,-90)]+[
           (1,s,t,a) for s,t,a in [('MENU_WAIT',0,-15),('IDLE',0,-90),('WALK_FAST',6,-90),('CROUCH_IDLE',0,-90)]],out/'fit.png')
    art(actor,out)
    if (PKG/'colors.json').exists():
        looks=[dict(name=c,mesh=fitted(out,i),clips={'IDLE':actor['clips']['IDLE']})
               for i,c in enumerate(read(PKG/'colors.json'))]
        strip(looks,[(i,'IDLE',0,y) for y in (-15,-90) for i in range(4)],out/'suits.png',w=210,h=287,scale=.304)
    if 'DSP_GROUND' in actor['clips']:
        for s,times in [('DSP_GROUND',[0,5,9,12,15,18,21,25,29,32,36,39]),
                        ('USP_GROUND',[0,4,7,9,11,13,15,17,22,26,33,38]),
                        ('NSP_GROUND',[0,3,5,6,7,9,11,14])]:
            strip([actor],[(0,s,t,-90) for t in times],out/(s+'.png'),w=396,h=248,scale=.224)
    print(out/'fit.png',flush=True)


if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    main(WORK/sys.argv[1])
