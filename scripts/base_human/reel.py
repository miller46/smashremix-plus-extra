"""Render the full comparison at 30 fps on the 60-tick source clock.

Run after review.py, under the shared heavy lease. Samples every other tick
across cuts, with two cycles per loop. This is an in-place acting study.
"""
import json
import os
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont
from review import render


GROUPS = [
    ('Presentation','MENU_WAIT MENU_SELECTED ENTRY_START ENTRY_END'),
    ('Movement','IDLE WALK_SLOW WALK_MEDIUM WALK_FAST TURN DASH RUN RUN_TURN RUN_BRAKE'),
    ('Crouching','CROUCH CROUCH_IDLE CROUCH_END'),
    ('Air movement','JUMP_SQUAT JUMP_F FALL LANDING_LIGHT JUMP_B AIR_JUMP_F AIR_JUMP_B FALL_AERIAL LANDING_HEAVY'),
    ('Ground attacks','JAB_1 JAB_2 FTILT_HIGH FTILT FTILT_LOW UTILT DTILT DASH_ATTACK FSMASH USMASH DSMASH'),
    ('Air attacks','NAIR LANDING_NAIR FAIR LANDING_FAIR BAIR LANDING_BAIR UAIR LANDING_UAIR DAIR LANDING_DAIR'),
    ('Grappling','GRAB GRAB_PULL THROW_F GRAB_PULL THROW_B'),
    ('Gestures','TAUNT MENU_VICTORY_1 MENU_VICTORY_2 MENU_LOSE')]


def full(dest):
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    page = (dest/'index.html').read_text(encoding='utf8')
    p = json.loads(page.split('const p=',1)[1].split(';\nconst get=id=>',1)[0])
    keys = {k for _,slots in GROUPS for k in slots.split()}
    assert keys==set(p['actors'][0]['clips'])-{'REST'}
    actors = [dict(a,clips={k:p['bodies'][v] for k,v in a['clips'].items()}) for a in p['actors']]
    width,height = 216,258
    font = ImageFont.truetype('arialbd.ttf',14)
    regular = ImageFont.truetype('arial.ttf',14)
    def panel(pics,title,slot):
        frame = Image.new('RGB',(3*width,height+60),'#111d2f')
        d = ImageDraw.Draw(frame)
        for i,pic in enumerate(pics):
            frame.paste(pic,(width*i,28))
            d.text(((i+.5)*width,14),actors[i]['name'].upper(),anchor='mm',font=font,
                   fill=['#ff9984','#61d9c0','#abc8ff'][i])
        d.text((14,height+44),title+'    /    '+slot.replace('_',' ').title(),font=font,fill='white',anchor='lm')
        d.text((3*width-14,height+44),p['version']+'    /    In place',font=regular,fill='#b6c6dc',anchor='rm')
        return frame.quantize(colors=128,method=Image.Quantize.FASTOCTREE)
    frames = []
    clock = 0
    for title,slots in GROUPS:
        plan = []
        for slot in slots.split():
            clip = actors[0]['clips'][slot]
            n = clip['n']-1
            count = n*(2 if clip['loop'] else 1)
            angle = -22 if slot.startswith('MENU_') else -90
            plan.extend((slot,t%n,angle) for t in range(clock%2,count,2))
            clock += count
        for start in range(0,len(plan),84):
            cuts = plan[start:start+84]
            used = {k for k,t,a in cuts}
            subset = [dict(a,clips={k:a['clips'][k] for k in used}) for a in actors]
            meta = dict(actors=subset,width=width,height=height,ground=220,scale=.22)
            images = render(meta,[(i,k,t,a) for k,t,a in cuts for i in range(3)])
            frames.extend(panel(images[3*i:3*i+3],title,k) for i,(k,_,_) in enumerate(cuts))
        print(title,clock,flush=True)
    times = [10*(round((i+1)*10/3)-round(i*10/3)) for i in range(len(frames))]
    frames[0].save(dest/'complete.gif',save_all=True,append_images=frames[1:],loop=0,duration=times,optimize=False)
    print(len(keys),'actions',len(frames),'frames',sum(times),'ms')


if __name__=='__main__':
    full(Path(sys.argv[1]))
