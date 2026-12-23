"""Study each attack from the source or from its packed bindings."""
from normals import *
from stage import OUT
import view
from PIL import Image,ImageDraw
from view import label
ROWS=[
 ('JAB_1',[0,1,2,4,6]),('JAB_2',[0,2,3,6,9]),
 ('DASH_ATTACK',[0,2,5,9,14,18,24,32]),('FTILT_HIGH',[1,3,4,6,11]),
 ('FTILT',[1,3,4,6,11]),('FTILT_LOW',[1,3,4,6,11]),
 ('UTILT',[2,4,6,8,11]),('DTILT',[1,2,4,7,10]),
 ('FSMASH_HIGH',[2,5,7,9,12]),('FSMASH',[2,5,7,9,12,16,19,23]),
 ('FSMASH_LOW',[2,5,7,9,12]),('USMASH',[4,8,10,12,15]),
 ('DSMASH',[4,8,11,13,16,19,23,26])]
def sheet(actor,angle,file,rows=ROWS):
    w,h=223,166
    views=[]
    cells=[(s,ts[i:i+5]) for s,ts in rows for i in range(0,len(ts),5)]
    page=Image.new('RGB',(5*w,h*len(cells)),'#192638')
    d=ImageDraw.Draw(page)
    points=[]
    for j,(slot,ticks) in enumerate(cells):
        for i,t in enumerate(ticks):
            offset=0 if slot.startswith('FSMASH') or slot in ('USMASH','DSMASH') else 176
            scale=.12 if slot in ('USMASH','DSMASH') else .148
            views.append(dict(slot=slot+str(t),width=w,height=h,scale=scale,
              offset=(-1 if angle<0 else 1)*offset,angle=angle,elevation=0,ground=153))
            x,y=w*i,j*h
            points.append((x,y))
            d.line((x+2,y+153,x+w-2,y+153),fill='#45536a')
            label(d,(x+6,y+5),(slot+'   ' if i==0 else '')+str(t),12,color='#ffce7b')
    view.actors=[actor]
    for xy,img in zip(points,view.images(views)):
        page.paste(img,xy,img)
    page.save(OUT/file)
if __name__=='__main__':
    actor=dict(f=mesh(model)['f'],v=coords.round(3).tolist(),
               frames={s+str(t):act(s,t).round(5).tolist() for s,ts in ROWS for t in ts})
    sheet(actor,-84,'study.png')
    sheet(actor,58,'kick.png',ROWS[8:])
