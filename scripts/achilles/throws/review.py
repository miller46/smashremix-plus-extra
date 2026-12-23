"""A06 actor, source checks, and paired playback from the compiled motion samples."""
from clinch import *
from stage import OUT,DEST,PARENT
import check,view
HERE=Path(__file__).resolve().parent
from PIL import Image,ImageDraw
folder=OUT/sys.argv[1]
read=check.read
def gather():
    actor=check.collect(META,act)
    vertices=np.array(actor['v'])
    def gap(a,b):
        m=(np.array(actor['frames'][a])-np.array(actor['frames'][b]))[vertices[:,0]]
        return float(np.linalg.norm(np.einsum('nij,nj->ni',m[:,:,:3],vertices[:,1:])+m[:,:,3],axis=1).max())
    seams={a+' / '+b:round(gap(a,b),3) for a,b in [('IDLE0','GRAB0'),('GRAB20','IDLE0'),
            *((f'GRAB{t}','GRAB_PULL0') for t in range(4,8)),('GRAB_PULL8','GRAB_WAIT0'),
            ('GRAB_WAIT0','THROW_F0'),('GRAB_WAIT0','THROW_B0'),('THROW_F24','IDLE0'),('THROW_B29','IDLE0')]}
    print(seams,flush=True)
    assert max(seams.values())<3
    check.write(OUT/'seams.json',seams)
    actor['frames']={k:m for k,m in actor['frames'].items() if k.startswith((*META,'IDLE'))}
    # Include both stages of the hold and release with the same geometry and scale.
    check.DEST=PARENT
    check.info=read(PARENT/'source-manifest.json')
    poses=[('GRAB',6,4,'Catch'),('GRAB_PULL',12,8,'Lock'),('THROW_F',16,9,'Drive'),
           ('THROW_B',10,9,'Lift'),('THROW_B',18,12,'Toss')]
    w,h=245,173
    page=Image.new('RGB',(5*w,h*2+37),'#121f30')
    d=ImageDraw.Draw(page)
    cases=[]
    for j,(s,old,new,label) in enumerate(poses):
        actor['frames']['old'+str(j)]=list(check.decode(s))[old].round(6).tolist()
        view.label(d,(j*w+14,7),label,17,'cambriab.ttf',color='#ffd27e')
        for k in range(2):
            x,y=j*w,k*h+37
            d.rectangle((x+1,y,x+w-2,y+h-2),fill='#23354b' if k else '#192c40')
            d.line((x+1,y+h-14,x+w-2,y+h-14),fill='#657589')
            view.label(d,(x+7,y+7),['A05','A06'][k],12,color='#bdd5f0' if not k else '#ffcb77')
            cases.append(dict(slot=s+str(new) if k else 'old'+str(j),width=w,height=h,
                            scale=.15,offset=-60 if j<3 else 8,angle=-79,elevation=0,ground=h-14))
    view.actors=[actor]
    for i,img in enumerate(view.images(cases)):
        page.paste(img,(i//2*w,37+i%2*h),img)
    page.save(OUT/'comparison.png')
    check.write(OUT/'actor.json',actor)
def page():
    partner=read(folder/'partner.json')
    runs=read(folder/'grips.json')
    assert partner['sha256']==runs['sha256']==read(folder/'build.json')['sha256']
    info={r['slot']:r for r in runs['mirror'] if r['pct']==0 and r['face']==1}
    actor=read(OUT/'actor.json')
    actor['tint']={swatch(k)[0]:col for k,col in dict(bronze='2876aa',dark='1b3e63',gold='57cce2',
        rim='b4edf7',key='83ccff',plume='9ededf',flame='def2ff',crest='359ac6',blond='84c8ec',
        curl='366fa0',root='294c85',skin='d1845a',warm='af583e',light='e9ab85',navy='102035').items()}
    actor['moves']={s:dict(n=n,marks=m) for s,(n,_,m) in META.items()}
    actor['grip']=info
    actor['hits']=HITS
    actor['partner']=partner['frames']
    actor['grab']=check.info['geometry']['grab']
    html=(HERE/'index.html').read_text(encoding='utf8')
    css=(HERE.parent/'specials/specials.html').read_text(encoding='utf8').split('<style>')[1].split('</style>')[0]
    html=html.replace('/*SKIN*/',css)
    for tag,src in [('RASTER',view.HERE/'draw.js'),('PLAYER',HERE/'player.js')]:
        html=html.replace('/*'+tag+'*/',src.read_text(encoding='utf8'))
    html=html.replace('/*ACTOR*/',json.dumps(actor,separators=(',',':'),allow_nan=False))
    (OUT/'index.html').write_text(html,encoding='utf8')
if __name__=='__main__':
    if 'page' not in sys.argv:gather()
    if 'poses' not in sys.argv:page()
