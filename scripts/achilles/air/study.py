"""Side and counter views of the full figure without a game camera."""
from aerials import *
from stage import OUT
import view
from PIL import Image,ImageDraw
from view import label
TICKS=[[0,3,5,8,11,14,18],[2,4,6,7,9,12,17],[0,2,4,5,8,12,16],
       [2,4,6,8,10,14,17],[0,3,5,7,12,16,21]]
ROWS=[(s,t) for s,t in zip(AIR,TICKS)]+[(s,[round(i*META[s][0]/6) for i in range(7)]) for s in LAND]
def sheet(actor,angle,file):
    w,h=213,162
    views=[]
    page=Image.new('RGB',(7*w,h*len(ROWS)),'#192638')
    d=ImageDraw.Draw(page)
    for j,(slot,ticks) in enumerate(ROWS):
        for i,t in enumerate(ticks):
            scale=.145 if slot not in ('UAIR','DAIR') else .112
            offset={'FAIR':190,'BAIR':-79}.get(slot,0)
            y0=105 if slot=='DAIR' else 141 if slot=='UAIR' else 137 if j<5 else 149
            views.append(dict(slot=slot+str(t),width=w,height=h,scale=scale,
                offset=(-1 if angle<0 else 1)*offset,angle=angle,elevation=0,ground=y0))
            x,y=w*i,j*h
            if j>=5:d.line((x+2,y+y0,x+w-2,y+y0),fill='#45536a')
            label(d,(x+6,y+5),(slot+'   ' if i==0 else '')+str(t),12,color='#ffce7b')
    view.actors=[actor]
    for i,img in enumerate(view.images(views)):
        page.paste(img,(w*(i%7),h*(i//7)),img)
    page.save(OUT/file)
if __name__=='__main__':
    for t in range(14):
        m=act('LANDING_DAIR',t)[coords[:,0].astype(int)]
        y=np.einsum('ni,ni->n',m[:,1,:3],coords[:,1:])+m[:,1,3]
        if min(y)<0:print('Landing',t,int(coords[np.argmin(y),0]),round(min(y)))
    actor=dict(f=mesh(model)['f'],v=coords.round(3).tolist(),
               frames={s+str(t):act(s,t).round(5).tolist() for s,ts in ROWS for t in ts})
    sheet(actor,-84,'study.png')
