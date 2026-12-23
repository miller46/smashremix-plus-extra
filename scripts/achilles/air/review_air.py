"""Compare A04 and A05 with the same packed body and camera. Bundle a standalone player."""
from aerials import *
from pathlib import Path
from stage import OUT,DEST,PARENT
HERE=Path(__file__).resolve().parent
import check,study,view
from PIL import Image,ImageDraw

def gather():
    actor=check.collect(META,act,airborne=AIR)
    packed=np.array(actor['v'])
    report={}
    def vertex(key):
        m=np.array(actor['frames'][key])[packed[:,0]]
        return np.einsum('nij,nj->ni',m[:,:,:3],packed[:,1:])+m[:,:,3]
    def gap(a,b):return round(float(np.linalg.norm(vertex(a)-vertex(b),axis=1).max()),3)
    for s in AIR:
        landing='LANDING_'+s
        n=META[s][0]
        low=min(vertex(s+str(t))[:,1].min() for t in range(n+1))
        assert low>{'UAIR':-120,'DAIR':-340}.get(s,-3),(s,low)
        report[s]=dict(entry=gap(s+'0','FALL_AERIAL0'),
                       exit=gap(s+str(n),'FALL_AERIAL0'),
                       landing_end=gap(landing+str(META[landing][0]),'IDLE0'))
        assert max(report[s].values())<4,(s,report[s])
    print('Entry and exit errors',report)
    check.write(OUT/'transitions.json',report)
    actor['frames']={k:v for k,v in actor['frames'].items() if k.startswith((*META,'IDLE','FALL_AERIAL','LANDING_LIGHT','LANDING_HEAVY','JUMP_F'))}
    check.write(OUT/'actor.json',actor)
    study.sheet(actor,-84,'spear.png')
    study.sheet(actor,58,'shield.png')
    check.info=check.read(PARENT/'source-manifest.json')
    check.DEST=PARENT
    items=[('NAIR',8,5,'Neutral'),('FAIR',10,10,'Forward'),('BAIR',11,6,'Back'),
           ('UAIR',9,8,'Up'),('DAIR',12,10,'Down')]
    w,h=246,192
    page=Image.new('RGB',(5*w,h*2+39),'#142135')
    d=ImageDraw.Draw(page)
    views=[]
    for j,(s,old,new,label) in enumerate(items):
        actor['frames']['old'+s]=next(m for t,m in enumerate(check.decode(s)) if t==old).round(6).tolist()
        view.label(d,(j*w+14,8),label,17,'cambriab.ttf',color='#ffcf82')
        for k in range(2):
            x,y=j*w,k*h+39
            d.rectangle((x+1,y,x+w-2,y+h-2),fill='#263950' if k else '#1c2b3d')
            d.line((x+1,y+h-15,x+w-2,y+h-15),fill='#607895')
            view.label(d,(x+9,y+12),['A04','A05'][k],12,color='#cce1f7' if not k else '#ffcf82')
            views.append(dict(slot=s+str(new) if k else 'old'+s,width=w,height=h,ground=139,scale=.122,
                              offset=-121 if s=='FAIR' else 0,angle=-81,elevation=0))
    view.actors=[actor]
    for j,img in enumerate(view.images(views)):
        page.paste(img,(j//2*w,39+j%2*h),img)
    page.save(OUT/'comparison.png')

def page():
    html=(HERE/'index.html').read_text(encoding='utf8')
    skin=(HERE.parent/'specials/specials.html').read_text(encoding='utf8').split('<style>')[1].split('</style>')[0]
    html=html.replace('/*SKIN*/',skin)
    for tag,p in [('RASTER',view.HERE/'draw.js'),('PLAYER',HERE/'player.js'),
                  ('ACTOR',OUT/'actor.json'),('ATTACKS',OUT/'A05/air.json')]:
        raw=p.read_text(encoding='utf8')
        if p.suffix=='.json':raw=json.dumps(json.loads(raw),separators=(',',':'),allow_nan=False)
        html=html.replace('/*'+tag+'*/',raw)
    (OUT/'index.html').write_text(html,encoding='utf8')
if __name__=='__main__':
    if 'page' not in sys.argv:gather()
    if 'poses' not in sys.argv:page()
