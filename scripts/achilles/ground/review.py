"""Compare A03 and A04 with the same packed body and camera. Bundle a standalone player."""
from normals import *
from stage import HERE,OUT,DEST,PARENT
import check,poses,view
from PIL import Image,ImageDraw

def gather():
    actor=check.collect(META,act)
    packed=np.array(actor['v'])
    report={}
    def vertex(key):
        m=np.array(actor['frames'][key])[packed[:,0]]
        return np.einsum('nij,nj->ni',m[:,:,:3],packed[:,1:])+m[:,:,3]
    def diff(a,b):return round(float(np.linalg.norm(vertex(a)-vertex(b),axis=1).max()),3)
    for s,(n,_,marks) in META.items():
        name={'DASH_ATTACK':'RUN0','JAB_2':'JAB_16'}.get(s,'IDLE0')
        start=diff(s+'0',name)
        end=diff(s+str(n),'IDLE0')
        report[s]=dict(start=start,end=end)
        assert max(start,end)<4,(s,start,end)
    check.write(OUT/'transitions.json',report)
    print('Entry and exit errors',max(max(r.values()) for r in report.values()),flush=True)
    actor['frames']={k:v for k,v in actor['frames'].items() if k.startswith((*META,'IDLE','RUN','DASH'))}
    check.write(OUT/'actor.json',actor)
    poses.sheet(actor,-84,'spear.png')
    poses.sheet(actor,61,'shield.png')
    check.info=check.read(PARENT/'source-manifest.json')
    check.DEST=PARENT
    items=[('JAB_1',4,2,'Opener'),('UTILT',10,7,'Up tilt'),('FSMASH',14,10,'Forward smash'),
           ('USMASH',14,12,'Up smash'),('DSMASH',28,17,'Down smash')]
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
            view.label(d,(x+9,y+12),['A03','A04'][k],12,color='#cce1f7' if not k else '#ffcf82')
            views.append(dict(slot=s+str(new) if k else 'old'+s,width=w,height=h,ground=h-15,scale=.14,
                              offset=0 if s=='DSMASH' else -86,angle=-81,elevation=0))
    view.actors=[actor]
    for j,img in enumerate(view.images(views)):
        page.paste(img,(j//2*w,39+j%2*h),img)
    page.save(OUT/'comparison.png')

def page():
    html=(HERE/'index.html').read_text(encoding='utf8')
    skin=(HERE.parent/'specials/specials.html').read_text(encoding='utf8').split('<style>')[1].split('</style>')[0]
    html=html.replace('/*SKIN*/',skin)
    for tag,p in [('RASTER',view.HERE/'draw.js'),('PLAYER',HERE/'player.js'),
                  ('ACTOR',OUT/'actor.json'),('ATTACKS',OUT/'A04/ground.json')]:
        raw=p.read_text(encoding='utf8')
        if p.suffix=='.json':raw=json.dumps(json.loads(raw),separators=(',',':'),allow_nan=False)
        html=html.replace('/*'+tag+'*/',raw)
    (OUT/'index.html').write_text(html,encoding='utf8')
if __name__=='__main__':
    if 'page' not in sys.argv:gather()
    if 'poses' not in sys.argv:page()
