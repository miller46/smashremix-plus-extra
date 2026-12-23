"""One rendering path for the early poses and the verified export."""
from actions import *
from setup_pass import OUT
import view
from PIL import Image,ImageDraw
from view import label
ROWS=[
 ('SPEAR_WIND_GROUND',[0,1,2,4,5]),('SPEAR_FURY_GROUND',[0,2,3,4,8]),
 ('SPEAR_RELEASE_GROUND',[2,3,6,10,16]),('SPEAR_FURY_AIR',[1,3,5,9,15]),
 ('SHIELD_GROUND',[1,2,4,10,17]),('SHIELD_REACT_GROUND',[0,2,4,6,8]),
 ('USP_GROUND',[0,2,4,6,8]),('USP_AIR',[12,16,22,31,38])]
def sheet(actor,angle,file):
    w,h=252,188
    views=[]
    page=Image.new('RGB',(5*w,h*len(ROWS)),'#192638')
    d=ImageDraw.Draw(page)
    for j,(slot,ticks) in enumerate(ROWS):
        high=slot.startswith('USP')
        for i,t in enumerate(ticks):
            views.append(dict(slot=slot+str(t),width=w,height=h,scale=.139 if high else .165,
                offset=(-1 if angle<0 else 1)*(85 if high else 207),angle=angle,elevation=1,ground=174))
            x,y=w*i,j*h
            d.line((x+2,y+174,x+w-2,y+174),fill='#45536a')
            label(d,(x+7,y+4),(slot+'   ' if i==0 else '')+str(t),12,color='#ffce7b')
    view.actors=[actor]
    for i,img in enumerate(view.images(views)):
        page.paste(img,(w*(i%5),h*(i//5)),img)
    page.save(OUT/file)
if __name__=='__main__':
    actor=dict(f=mesh(model)['f'],v=coords.round(3).tolist(),
               frames={s+str(t):act(s,t).round(5).tolist() for s,ts in ROWS for t in ts})
    sheet(actor,-83,'blocking.png')
    sheet(actor,47,'blocking-2.png')
