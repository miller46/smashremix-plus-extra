"""Render verified joints at their command ticks. Compare the same actor and camera to A02."""
from actions import *
from setup_pass import HERE,OUT,A02,PARENT,DEST
import check,poses,view
from PIL import Image,ImageDraw
def gather():
    actor=check.collect(META,act)
    prior,place=check.info,check.DEST
    try:
        check.info=check.read(PARENT/'source-manifest.json')
        check.DEST=PARENT
        for slot in ['SPEAR_HOLD_GROUND','SPEAR_RELEASE_GROUND','SHIELD_GROUND','SHIELD_REACT_GROUND','USP_GROUND']:
            for t,m in enumerate(check.decode(slot)):
                actor['frames']['old'+slot+str(t)]=m.round(6).tolist()
    finally:check.info,check.DEST=prior,place
    return actor

def compare(actor):
    items=[('SPEAR_HOLD_GROUND',4,4,'Draw'),('SPEAR_RELEASE_GROUND',6,4,'Thrust'),('SHIELD_GROUND',10,5,'Shield'),
           ('SHIELD_REACT_GROUND',7,7,'On reflect'),('USP_GROUND',10,10,'Ascent')]
    w,h=270,240
    page=Image.new('RGB',(w*5,2*h+68),'#172436')
    d=ImageDraw.Draw(page)
    view.label(d,(16,10),'Achilles    /    A02 and A03',26,'cambriab.ttf')
    views=[]
    for j,(key,before,after,desc) in enumerate(items):
        view.label(d,(w*j+16,47),desc,15,color='#ffd383')
        for r in range(2):
            x,y=j*w,r*h+68
            d.rectangle((x+2,y+3,x+w-2,y+h-1),fill='#25344b' if r else '#1e2d42')
            view.label(d,(x+12,y+11),['A02','A03'][r],13,color='#ffe0a8' if r else '#bfcfe4')
            d.line((x+3,y+218,x+w-3,y+218),fill='#53637b')
            slot='old'+key+str(before) if not r else ('SPEAR_FURY_GROUND' if j==1 else key)+str(after)
            views.append(dict(slot=slot,width=w,height=h,scale=.173,ground=218,offset=-177,angle=-79,elevation=1))
    view.actors=[actor]
    for j,img in enumerate(view.images(views)):
        page.paste(img,(j//2*w,68+j%2*h),img)
    page.save(OUT/'comparison.png')

def player():
    source=(HERE/'specials.html').read_text(encoding='utf8')
    for tag,p in [('RASTER',view.HERE/'draw.js'),('PLAYER',HERE/'player.js'),('ACTOR',OUT/'actor.json'),
        ('CUES',OUT/'A03/specials.json'),('FLIGHT',OUT/'A03/flight.json')]:
        source=source.replace('/*'+tag+'*/',p.read_text(encoding='utf8'))
    (OUT/'index.html').write_text(source,encoding='utf8')
if __name__=='__main__':
    if 'page' not in sys.argv:
        actor=gather()
        compare(actor)
        poses.sheet(actor,-86,'spear.png')
        poses.sheet(actor,57,'shield.png')
        actor['frames']={k:v for k,v in actor['frames'].items() if any(k.startswith(n) for n in (*META,'IDLE','FALL','LANDING_SPECIAL','LANDING_LIGHT'))}
        (OUT/'actor.json').write_text(json.dumps(actor,separators=(',',':'),allow_nan=False))
    if 'poses' not in sys.argv:player()
