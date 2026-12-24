"""Pack static garments in memory and inspect their exported display lists.

Run under the heavy lease. Only original clothing geometry leaves this test.
"""
from collections import Counter
import json
import math
import os
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from review import BASE, ROOT, PROFILE, bind, display_triangles, encode, floats, read, render
from scripts.blitz_humanoid.model import build_model
from scripts.blitz_humanoid.profile import read_donor
from wardrobe import Garment, CUTS
from wardrobe_props import Prop


def placement():
    # Separate the sleeves a little for the static shop display.
    world = np.tile(np.eye(4),(25,1,1))
    world[:,:3] = bind()[0]
    for j,side in ((4,1),(10,-1)):
        a = side*.24
        mat = np.eye(4)
        mat[:2,:2] = ((math.cos(a),-math.sin(a)),(math.sin(a),math.cos(a)))
        shoulder = world[j,:3,3]
        mat[:3,3] = shoulder-mat[:3,:3]@shoulder
        world[j:j+2] = mat@world[j:j+2]
    world[:,1,3] -= world[2,1,3]-139
    return world


def key(j,points,tint):
    return j,tuple(tuple(round(v) for v in p) for p in points),tuple(tint)


def inspect(garment,main,model):
    triangles = [dict(joint=j,vertices=pts,color=rgba) for j,pts,rgba,_ in garment.faces]
    _,packed,report = build_model(PROFILE,main,model,triangles)
    actual = []
    for j,offset in report['display_offsets'].items():
        for face in display_triangles(packed,offset):
            assert len({tuple(p[6:]) for p in face})==1
            actual.append(key(j,[p[:3] for p in face],face[0][6:]))
    expected = [key(j,pts,tint) for j,pts,tint,_ in garment.faces]
    assert Counter(expected)==Counter(actual)
    return actual,dict(triangles=len(actual),added_bytes=len(packed)-len(model),
                       max_rounding_error=report['max_local_quantization_error'])


def sample(name,faces,world):
    verts,corners,ids = [],[],{}
    for j,points,tint in faces:
        for p in points:
            key = (j,*p)
            if key not in ids:
                ids[key] = len(verts)
                verts.append(key)
            corners.extend((ids[key],0,0,*tint[:3]))
    geo = dict(verts=floats(verts),corners=floats(corners),material=encode(bytes(len(faces))),
               atlas=[dict(w=1,h=1,rgb=encode(bytes([255]*3)))],scale=1)
    return dict(name=name,mesh=geo,clips={'REST':dict(n=1,world=floats(world[:,:3]))})


def draw_sheet(out,names,actors,figures):
    # Display each cut with a different default size. The fit sheet also
    # compares all three reference sizes at exactly the same camera scale.
    paper,ink,muted,accent = '#f2f0e9','#192d35','#4a6268','#b53e29'
    regular,bold = 'arial.ttf','arialbd.ttf'
    def font(size,face=bold):
        return ImageFont.truetype(face,size)
    def tile(pic,w,h):
        px = np.array(pic)
        mask = ((px[:,:,2].astype(int)-px[:,:,0])==22)&((px[:,:,1].astype(int)-px[:,:,0])==9)
        px[mask,3] = 0
        return Image.fromarray(px).resize((w,h),Image.Resampling.LANCZOS)
    def shots(keys):
        meta = dict(actors=actors,width=880,height=650,ground=582,scale=2.0,studio=False)
        return render(meta,[(i,'REST',0,a) for i,a in keys])
    img = Image.new('RGB',(1816,1088),paper)
    d = ImageDraw.Draw(img)
    d.text((54,40),'BASE HUMAN    /    WARDROBE    01',font=font(22),fill=accent)
    d.text((52,79),'Seven cuts for three builds',font=font(53),fill=ink)
    d.text((1762,105),'STATIC MESHES     /     N64 COLOR STUDY',font=font(20),anchor='ra',fill=muted)
    d.line((54,158,1762,158),fill=ink,width=2)
    choices = [0,1,2,0,2,1,0]
    labels = ['Rolled chambray','Frock coat','Double-breasted','Sideline vest','Ivory tailoring','Zip cardigan','Island print']
    keys = [(i*3+pick,(-7,9,-10,9,-8,7,-10)[i]) for i,pick in enumerate(choices)]
    for i,pic in enumerate(shots(keys)):
        x,y = 54+i%4*430,184+i//4*420
        d.rounded_rectangle((x,y,x+415,y+337),radius=11,fill='#dce3df')
        cut = tile(pic,416,307)
        img.paste(cut,(x,y+15),cut)
        d.text((x+2,y+355),f'{i+1:02}',font=font(22),fill=accent)
        d.text((x+46,y+354),labels[i],font=font(23),fill=ink)
        d.text((x+46,y+387),names[choices[i]]+'   /   '+str(figures[keys[i][0]]['triangles'])+' triangles',
               font=font(16,regular),fill=muted)
    x,y = 1344,604
    d.rounded_rectangle((x,y,x+415,y+337),radius=11,fill=ink)
    d.text((x+28,y+29),'FIT CHECKS',font=font(18),fill='#91d1c4')
    d.text((x+26,y+60),'21 / 21',font=font(52),fill=paper)
    for k,line in enumerate(('Core, Tall and Stout','Front and profile views','Vertex colors  /  no textures','Static clothing only')):
        d.text((x+28,y+146+37*k),line,font=font(22,regular),fill=paper)
    d.line((54,1040,1762,1040),fill=ink)
    d.text((54,1054),'W01     /     Garments shown at a common scale. Each sample uses the decoded mesh.',font=font(16,regular),fill=muted)
    img.save(out/'wardrobe.png')
    fits = Image.new('RGB',(1584,1548),'#dce3df')
    draw = ImageDraw.Draw(fits)
    for j,name in enumerate(names):
        draw.text((j*528+264,27),name+'     /     FRONT + SIDE',font=font(18),anchor='mm',fill=ink)
    for i,cut in enumerate(CUTS):
        pics = shots([(3*i+j,a) for j in range(3) for a in (0,-90)])
        for k,pic in enumerate(pics):
            x,y = k*264,54+i*212
            t = tile(pic,264,195)
            fits.paste(t,(x,y),t)
            draw.line((x,y,x+263,y),fill='#adbfb9')
        draw.text((8,57+i*212),cut,fill=muted,font=font(14))
    fits.save(out/'sizes.png')


def accessories(out,main,model,geometry):
    props = ['Stovepipe','Fedora','Aviators','Palette','Pines']
    metrics,actors = [],[]
    world = np.tile(np.eye(4),(25,1,1))
    world[:,1,3] = 114
    for name in props:
        faces,info = inspect(Prop(name),main,model)
        actors.append(sample(name,faces,world))
        geometry[name] = faces
        metrics.append(dict(style=name,**info))
    meta = dict(actors=actors,width=640,height=560,ground=540,scale=2.2,studio=False)
    sheet = Image.new('RGB',(1712,764),'#f2f0e9')
    d = ImageDraw.Draw(sheet)
    d.text((44,32),'W01     /     ACCESSORIES',fill='#b53e29',font=ImageFont.truetype('arialbd.ttf',21))
    d.text((42,68),'Hats, glasses and a little landscape',fill='#192d35',font=ImageFont.truetype('arialbd.ttf',44))
    for i,pic in enumerate(render(meta,[(i,'REST',0,a) for a in (0,-53) for i in range(5)])):
        x,y = 42+i%5*326,151+i//5*285
        px = np.array(pic)
        mask = ((px[:,:,2].astype(int)-px[:,:,0])==22)&((px[:,:,1].astype(int)-px[:,:,0])==9)
        px[mask,:3] = [220,227,223]
        sheet.paste(Image.fromarray(px).resize((320,280),Image.Resampling.LANCZOS),(x,y))
        if i<5:
            d.text((x,734),props[i],font=ImageFont.truetype('arialbd.ttf',18),anchor='lm',fill='#192d35')
    sheet.save(out/'accessories.png')
    (out/'props.json').write_text(json.dumps(metrics,indent=2))


def run(out):
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    people = read(BASE/'people.json')
    assert list(people)==['Core','Tall','Stout']
    _,main,model = read_donor(ROOT/'smashremix/roms/original.z64')
    out.mkdir(parents=True,exist_ok=True)
    world = placement()
    actors,figures = [],[]
    geometry = {}
    for cut in CUTS:
        for name,person in people.items():
            faces,metrics = inspect(Garment(cut,person),main,model)
            actors.append(sample(cut+' '+name,faces,world))
            figures.append(dict(style=cut,size=name,**metrics))
            geometry[cut+' '+name] = [[j,[(world[j]@[*p,1])[:3].tolist() for p in pts],rgba] for j,pts,rgba in faces]
    draw_sheet(out,list(people),actors,figures)
    accessories(out,main,model,geometry)
    (out/'geometry.json').write_text(json.dumps(geometry,separators=(',',':')))
    (out/'report.json').write_text(json.dumps(figures,indent=2))
    print('Verified',len(actors),'meshes',sum(f['triangles'] for f in figures),'display triangles')


if __name__=='__main__':
    run(Path(sys.argv[1]))
