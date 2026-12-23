"""Render the A02 action set at native scale and in a portable motion player."""
from motion import *
import view
from PIL import Image, ImageDraw
from view import label
import os
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
from check import collect
from sequences import sequences,clip
def view_at(slot,i,angle=-77,size=248,scale=.225,height=200,ground=183,offset=None,**other):
    if offset is None:offset=72 if angle>10 else -72 if angle<-10 else 0
    return dict(slot=slot+str(i),angle=angle,width=size,height=height,scale=scale,ground=ground,offset=offset,elevation=2,**other)
def sheet(name,rows,angle):
    w,h=252,204
    im=Image.new('RGB',(5*w,len(rows)*h),'#1a2538')
    d=ImageDraw.Draw(im)
    views=[]
    for r,(s,ts) in enumerate(rows):
        for c,i in enumerate(ts):
            x,y=c*w,r*h
            label(d,(x+8,y+5),(s+'  ' if c==0 else '')+str(i),12,color='#ffc56b')
            d.line((x+3,y+184,x+w-3,y+184),'#495268')
            views.append(view_at(s,i,angle,w,.15 if s.startswith('USP') or s.endswith('SPECIAL') else .209,h,184))
    for j,frame in enumerate(view.images(views)):
        im.paste(frame,((j%5)*w,(j//5)*h),frame)
    im.save(OUT/(name+'.png'))

ground=[('IDLE',[0,16,35,43,67]),('WALK_MEDIUM',[0,12,24,35,42]),('WALK_FAST',[0,4,8,12,16]),
        ('DASH',[0,2,5,8,10]),('RUN',[0,3,6,10,16]),('RUN_BRAKE',[0,4,8,13,23])]
air=[('JUMP_SQUAT',[0,1,2,3,4]),('JUMP_F',[0,8,17,25,35]),('FALL_AERIAL',[0,6,12,18,24]),
     ('LANDING_HEAVY',[0,2,4,6,11]),('FALL_SPECIAL',[0,6,12,18,24]),('LANDING_SPECIAL',[0,4,8,15,24])]
def page(actor):
    page=(HERE/'player.html').read_text(encoding='utf8')
    page=page.replace('/*RASTER*/',(view.HERE/'draw.js').read_text(encoding='utf8'))
    for tag,item in [('ACTOR',actor),('SEQUENCES',sequences)]:
        page=page.replace('/*'+tag+'*/',json.dumps(item,separators=(',',':'),allow_nan=False))
    (OUT/'index.html').write_text(page,encoding='utf8')

def comparison():
    import reference
    old=reference._idle(*reference.REFERENCES[0])
    view.actors.append(old)
    w,h=410,367
    im=Image.new('RGB',(3*w,2*h+85),'#1a2538')
    d=ImageDraw.Draw(im)
    label(d,(24,15),'Achilles',35,'cambriab.ttf')
    label(d,(3*w-30,32),'GUARD    /    SAME CAMERA SCALE',15,color='#ffd38b',anchor='ra')
    views=[]
    for i,(actor,title,t) in enumerate([(1,'R43',0),(0,'A02   /   Ready',0),(0,'A02   /   Shield check',43)]):
        label(d,(i*w+23,70),title,18)
        for side in [-1,1]:
            views.append(view_at('IDLE',t,90*side,w,.374,h,321,0 if actor else side*75,id=actor,unlit=True))
    for j,img in enumerate(view.images(views)):
        x,y=j//2*w,j%2*h+91
        d.line((x+10,y+321,x+w-10,y+321),'#657693')
        im.paste(img,(x,y),img)
    im.save(OUT/'comparison.png')
    view.actors.pop()

def loops():
    w,h=302,246
    parts=[('Guard',sequences['Guard'],62,.246),('Walk',sequences['Walk'],-77,.246),
           ('Run',clip('RUN'),-84,.246),('Jump',sequences['Jump'],-70,.174),
           ('Ordinary fall',clip('FALL_AERIAL'),-66,.2),('After Up B',clip('FALL_SPECIAL'),-66,.2)]
    frames=[Image.new('RGB',(w*3,h*2),'#172337') for i in range(96)]
    for j,(title,seq,az,scale) in enumerate(parts):
        count=len(seq)
        views=[view_at(slot,t,az,w,scale,h,h-20-lift*scale) for slot,t,lift in seq]
        sprites=list(view.images(views))
        x,y=j%3*w,j//3*h
        for k,im in enumerate(frames):
            draw=ImageDraw.Draw(im)
            draw.rectangle((x+2,y+2,x+w-2,y+h-2),fill='#213149')
            label(draw,(x+15,y+10),title,17,color='#ffcf7b')
            lift=seq[k%count][2]
            if j<4:
                draw.ellipse((x+w*.25,y+h-24,x+w*.75,y+h-15),fill='#162236')
            img=sprites[k%count]
            im.paste(img,(x,y),img)
    frames[0].save(OUT/'movement.gif',save_all=True,append_images=frames[1:],loop=0,
                   duration=[30,30,40]*32,disposal=1)
    frames[16].save(OUT/'overview.png')

if __name__=='__main__':
    actor=collect()
    view.actors=[actor]
    page(actor)
    comparison()
    if 'quick' in sys.argv:sys.exit()
    sheet('connections',[('USP_GROUND',[0,6,10,19,28]),('USP_GROUND',[30,32,34,36,38]),
          ('TURN',[0,3,6,9,12]),('RUN_TURN',[0,7,14,19,28]),('AIR_JUMP_F',[0,8,23,36,50])],-75)
    for tag,rows in [('ground',ground),('air',air)]:
        sheet(tag,rows,-90)
        sheet(tag+'-shield',rows,59)
    print('Rendered',len(actor['frames']),'poses')
    loops()
