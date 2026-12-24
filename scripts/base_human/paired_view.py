"""Two-body throw study. Run on the compiled ROM through check.py --paired.

Reuse the offline grip fixture's conventions. Pose the partner from the
installed CapturePulled and Thrown2 rows at one source tick per actor tick.
Neither the victim's live status clock nor the flight after release is modeled.
"""
import base64
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from review import mesh, render, floats, encode
from scripts.subzero.rotation_cubic_v1 import FT, BITS
from tests import test_scorpion_grabs_runtime as grab


def partner(case, other, action, count):
    base = case.labels['Character.'+other.upper()+'_character_struct']
    motion = case.rom.word(0x80128DD8+20*action)>>22
    assert motion < 0x3fe
    row = case.rom.word(base+0x64)+motion*12
    assert case.rom.word(row+8)==0x80000000
    raw = bytes(case.table[case.rom.word(row)].extract('data'))
    pointers,_ = FT.pointer_array(raw,FT.first_pointer_head(raw))
    assert len(pointers)==26
    root = np.tile(np.eye(4),(count,1,1))
    frames = []
    for i,ptr in enumerate(pointers):
        joint = case.profile['joints'][i-1]
        bind = joint['bind_local']
        rest = bind['rotation_radians']+bind['translation']+bind['scale'] if i else [0]*6+[1]*3
        track = FT.simulate16(raw,ptr,count)[0] if ptr is not None else [{}]*count
        local = np.array([grab.matrix([sample.get(b,v) for b,v in zip(BITS,rest)]) for sample in track])
        if not i:
            root = local
        else:
            parent = joint['parent']
            frames.append((root if parent is None else frames[parent])@local)
    return root,np.stack(frames,axis=1)


def together(case,other,size,slot,count):
    pull = slot=='GRAB_PULL'
    status = 0xab if pull else 0xba
    root,body = partner(case,other,status,count)
    cpu = case.fixture(facing=1)
    case.capture_victim(cpu)
    cpu.write(grab.VFP+0x24,status)
    if not pull:
        cpu.write(grab.FP+0x24,169 if slot=='THROW_F' else 170)
    result = []
    for tick in range(count):
        case.set_pose(cpu,slot,tick)
        for k in range(3):
            cpu.float_at(grab.VTOP+0x40+4*k,size)
            cpu.float_at(grab.CHILD+0x1c+4*k,float(root[tick,k,3]))
        cpu.run(case.label('victim_physics_'),a0=grab.V)
        def top(addr):
            return grab.matrix([cpu.float_at(addr+off+4*i) for off in (0x30,0x1c,0x40) for i in range(3)])
        own = top(grab.TOP)@np.array(grab.worlds(case.tracks[slot],tick,case.profile)[:25])
        held = top(grab.VTOP)
        delta = (held@root[tick]-own[12])[:3,3]
        assert np.linalg.norm(delta[[0,2]] if pull else delta)<.02
        result.append(np.concatenate([own,held@body[tick]])[:,:3])
    return result


def combined(first,second,frames):
    def rows(obj,key,n):
        return np.frombuffer(base64.b64decode(obj[key]),'<f4').reshape(-1,n)
    a,b = rows(first,'verts',4),rows(second,'verts',4).copy()
    b[:,0] += 25
    ca,cb = rows(first,'corners',6),rows(second,'corners',6).copy()
    cb[:,0] += len(a)
    materials = base64.b64decode(first['material'])+bytes(
        v+len(first['atlas']) for v in base64.b64decode(second['material']))
    geo = dict(verts=floats(np.vstack([a,b])),corners=floats(np.vstack([ca,cb])),
               material=encode(materials),atlas=first['atlas']+second['atlas'],scale=1)
    # Two consecutive 25-joint blocks share the same depth buffer.
    return dict(mesh=geo,clips=dict(pair=dict(world=floats(frames),n=2*len(frames))))


def pairs(cases,people,out,dest):
    models = {k:mesh(out,k)[0] for k in people}
    actors = []
    for case in cases:
        for name,p in people.items():
            frames = []
            for slot,count in [('GRAB_PULL',15),('THROW_F',17),('THROW_B',19)]:
                frames.extend(together(case,name,p['scale'],slot,count))
            actors.append(combined(models[case.name],models[name],frames))
    w,h = 248,228
    meta = dict(actors=actors,width=w,height=h,ground=206,scale=.192)
    font = ImageFont.truetype('arialbd.ttf',15)
    timeline = [*range(32),*range(15),*range(32,51)]
    images = []
    # A front view distinguishes depth separation from a side-view overlap.
    cross = render(meta,[(i,'pair',2*(32+t),90) for t in (9,12,15) for i in range(9)])
    for k,tick in enumerate((9,12,15)):
        panel = Image.new('RGB',(3*w,3*h+30),'#101722')
        d = ImageDraw.Draw(panel)
        d.text((12,6),f'Back throw   /   tick {tick}     •     Front view     •     Core, Tall, Stout',font=font,fill='white')
        for j in range(9):
            panel.paste(cross[9*k+j],(j%3*w,30+j//3*h))
        panel.save(dest/f'cross-{tick}.png')
    for start in range(0,len(timeline),12):
        keys = timeline[start:start+12]
        frames = render(meta,[(i,'pair',t*2,0) for t in keys for i in range(9)])
        for k,t in enumerate(keys):
            sheet = Image.new('RGB',(3*w+77,3*h+83),'#101722')
            d = ImageDraw.Draw(sheet)
            title = 'Pull' if t<15 else 'Forward' if t<32 else 'Back'
            d.text((13,12),f'{title}   /   Offline throw study     •     Rows grab, columns receive     •     Through release',
                   font=font,fill='white')
            for i,name in enumerate(people):
                d.text((77+i*w+w//2,62),name,font=font,anchor='mm',fill='#65dac7')
                d.text((12,79+i*h+h//2),name,font=font,fill='#65dac7')
            for j in range(9):
                sheet.paste(frames[k*9+j],(77+j%3*w,79+j//3*h))
            images.append(sheet)
    # Keep the nominal tick clock across each group of three GIF frames.
    images[0].save(dest/'pairs.gif',save_all=True,append_images=images[1:],loop=0,
                   duration=[20,10,20]*(len(images)//3),optimize=False)
    for k in (14,31,59,65):
        images[k].save(dest/f'pair-{k}.png')
