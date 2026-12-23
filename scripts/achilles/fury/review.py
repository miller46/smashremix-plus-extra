"""Body, floor, contact and transition checks on native playback samples."""
from perform import *
from stage import OUT,DEST,PARENT
import check,view
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
def gather():
    actor=check.collect(META,act)
    vertices=np.array(actor['v'])
    def gap(a,b):
        m=(np.array(actor['frames'][a])-np.array(actor['frames'][b]))[vertices[:,0]]
        return float(np.linalg.norm(np.einsum('nij,nj->ni',m[:,:,:3],vertices[:,1:])+m[:,:,3],axis=1).max())
    seams={a+' / '+b:round(gap(a,b),3) for a,b in [('IDLE0','TAUNT0'),('TAUNT76','IDLE0'),
                ('ENTRY_START90','ENTRY_END0'),('ENTRY_END30','IDLE0')]}
    print(seams,flush=True)
    assert max(seams.values())<3
    check.write(OUT/'seams.json',seams)
    actor['frames']={k:m for k,m in actor['frames'].items() if k.startswith((*META,'IDLE'))}
    check.write(OUT/'actor.json',actor)
    return actor

def contact(actor):
    def world(m,p):return m[:,:3]@p+m[:,3]
    verts=np.array(actor['v'])
    lip=verts[verts[:,0]==6,1:]
    out={}
    # Check the front of the helmet, hair, bare neck and torso in shaft space.
    upper=verts[np.isin(verts[:,0],[2,7,8])]
    for s,(n,_,_) in META.items():
        distances=[]
        for t in range(n+1):
            m=np.array(actor['frames'][s+str(t)])
            shield,spear=m[6],m[12]
            body=m[upper[:,0]]
            xyz=np.einsum('nij,nj->ni',body[:,:,:3],upper[:,1:])+body[:,:,3]
            project=(xyz-spear[:,3])@spear[:,:3]
            within=project[(-340<project[:,1]) & (project[:,1]<313)]
            assert np.all(np.linalg.norm(within[:,::2],axis=1)>12),(s,t)
            points=(lip@shield[:,:3].T+shield[:,3]-spear[:,3])@spear[:,:3]
            points=points[(-345<points[:,1]) & (points[:,1]<310)]
            d=np.linalg.norm(points[:,::2],axis=1)
            distances.append(float(min(d,default=999)))
            if s=='TAUNT' and t in KNOCKS:
                assert 6<distances[-1]<8,(t,distances[-1])
                print('Rim',t,distances[-1])
            if s=='WIN_3' and t>=24:
                tip=world(spear,v(0,314,0))
                assert np.linalg.norm(tip-v(-162,1,43))<4,(t,tip)
        print(s,'near shaft',[(i,round(d,2)) for i,d in enumerate(distances) if d<7])
        out[s]=distances
    check.write(OUT/'clearance.json',out)

def sheet(actor):
    view.actors=[actor]
    cases=[]
    w,h=230,210
    lineup=[('ENTRY_START',-78,[6,19,25,46,73,84]),('TAUNT',-71,[7,12,32,40,49,54]),
            ('TAUNT',68,[7,12,32,40,49,54]),('WIN_1',-24,[0,13,21,24,29,84]),
            ('WIN_2',-20,[0,10,17,23,31,34]),('WIN_3',-19,[0,9,15,24,46,88])]
    page=Image.new('RGB',(w*6,h*len(lineup)),'#182433')
    pen=ImageDraw.Draw(page)
    for row,(s,a,poses) in enumerate(lineup):
        for col,t in enumerate(poses):
            x,y=w*col,h*row
            pen.rectangle((x+1,y,x+w-2,y+h-2),fill='#23354b' if row%2 else '#192c40')
            pen.line((x+1,y+h-12,x+w-2,y+h-12),fill='#657589')
            view.label(pen,(x+7,y+7),s+'  '+str(t),12,color='#ffcb77')
            cases.append(dict(slot=s+str(t),width=w,height=h,scale=.15 if not row or s=='WIN_1' else .18,
                        offset=-67 if a<0 else 67,angle=a,elevation=1,ground=h-12))
    for i,img in enumerate(view.images(cases)):
        page.paste(img,(i%6*w,i//6*h),img)
    page.save(OUT/'poses.png')
def page(actor):
    from smashremix_extra.audio.vadpcm import decode_aifc
    from stage import WORK
    import io,base64,wave
    pcm,hz=decode_aifc((WORK/'src/sounds/misc/parry.aifc').read_bytes())
    buf=io.BytesIO()
    with wave.open(buf,'wb') as sound:
        sound.setparams((1,2,16000,0,'NONE',''))
        sound.writeframes(np.array(pcm,dtype='<i2').tobytes())
    actor['ring']=base64.b64encode(buf.getvalue()).decode()
    actor['rim']={t:[round(9-143*cos(p[26])),-31,round(143*sin(p[26]))]
                    for t,p in zip(KNOCKS,(DRUM,DRUM,LAST))}
    actor['marks']={s:m for s,(_,_,m) in META.items()}
    html=(HERE/'index.html').read_text(encoding='utf8')
    css=(HERE.parent/'specials/specials.html').read_text(encoding='utf8').split('<style>')[1].split('</style>')[0]
    html=html.replace('/*SKIN*/',css)
    for tag,src in [('RASTER',view.HERE/'draw.js'),('PLAYER',HERE/'player.js')]:
        html=html.replace('/*'+tag+'*/',src.read_text(encoding='utf8'))
    html=html.replace('/*ACTOR*/',json.dumps(actor,separators=(',',':'),allow_nan=False))
    (OUT/'index.html').write_text(html,encoding='utf8')
    print('Built offline player with',len(pcm),'sample strike, source rate',hz)

def compare(actor):
    check.DEST=PARENT
    check.info=check.read(PARENT/'source-manifest.json')
    old=list(check.decode('TAUNT'))
    w,h=236,182
    page=Image.new('RGB',(5*w,h*2+38),'#121f30')
    d=ImageDraw.Draw(page)
    cases=[]
    view.actors=[actor]
    for j,(t,label) in enumerate([(7,'Wind up'),(12,'First strike'),(22,'Answer'),(40,'Crash'),(54,'Challenge')]):
        actor['frames']['old'+str(t)]=old[t].round(6).tolist()
        view.label(d,(j*w+14,7),label,17,'cambriab.ttf',color='#ffd27e')
        for k in range(2):
            x,y=j*w,k*h+38
            d.rectangle((x+1,y,x+w-2,y+h-2),fill='#23354b' if k else '#192c40')
            d.line((x+1,y+h-14,x+w-2,y+h-14),fill='#657589')
            view.label(d,(x+7,y+7),['A06b','A07'][k]+'   /   '+str(t),12,color='#bdd5f0' if not k else '#ffcb77')
            cases.append(dict(slot=('TAUNT' if k else 'old')+str(t),width=w,height=h,
                            scale=.147,offset=-135,angle=-72,elevation=0,ground=h-14))
    for i,img in enumerate(view.images(cases)):
        page.paste(img,(i//2*w,38+i%2*h),img)
    page.save(OUT/'comparison.png')

if __name__=='__main__':
    actor=check.read(OUT/'actor.json') if 'cached' in sys.argv else gather()
    contact(actor)
    sheet(actor)
    page(actor)
    compare(actor)
