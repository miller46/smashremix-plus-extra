"""Review A08 using the packed native transforms and display triangles."""
from presentation import *
from stage import OUT,DEST,PREVIOUS
import view,check,badges
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
actor=check.read(OUT/'actor.json')
view.actors=[actor]

def sheet():
    cases=[]
    w,h=198,192
    rows=[('SELECTED',[0,10,20,37,62,96]),('LOSS',[0,16,27,32,44,58])]
    img=Image.new('RGB',(w*6,h*4),'#162537')
    d=ImageDraw.Draw(img)
    for j,angle in enumerate((0,-66)):
        for i,(slot,ts) in enumerate(rows):
            for k,t in enumerate(ts):
                x,y=w*k,h*(2*j+i)
                if i:d.rectangle((x,y,x+w,y+h-2),fill='#1e3047')
                d.line((x,y+h-15,x+w,y+h-15),fill='#566783')
                view.label(d,(x+6,y+4),slot+'  '+str(t),11,color='#ffc268')
                cases.append(dict(slot=slot+str(t),angle=angle,width=w,height=h,elevation=0,
                        scale=.16 if slot=='SELECTED' else .195,ground=h-15,offset=-55 if j else 0))
    for i,pic in enumerate(view.images(cases)):img.paste(pic,(i%6*w,i//6*h),pic)
    img.save(OUT/'poses.png')

def inspect():
    verts=np.array(actor['v'])
    neck=verts[np.isin(verts[:,0],[2,7,8])]
    closest=1000
    for s,(n,_,_) in META.items():
        for t in range(n+1):
            m=np.array(actor['frames'][s+str(t)])
            body=m[neck[:,0]]
            xyz=np.einsum('nij,nj->ni',body[:,:,:3],neck[:,1:])+body[:,:,3]
            shaft=m[12]
            p=(xyz-shaft[:,3])@shaft[:,:3]
            q=p[(-340<p[:,1])&(p[:,1]<310)]
            if len(q):closest=min(closest,np.linalg.norm(q[:,::2],axis=1).min())
            if s=='LOSS':assert np.linalg.norm(shaft[:,3]+314*shaft[:,1]-v(-181,1,177))<3
    print('Shaft centre to nearest head or torso vertex',closest)
    assert closest>14
    assert actor['frames']['LOSS0']==actor['frames']['LOSS58']
    assert actor['frames']['SELECTED0']==actor['frames']['IDLE0']

if __name__=='__main__':
    sheet()
    inspect()

def player(folder):
    from base64 import b64encode
    import json
    source=check.read(PREVIOUS/'actor.json')
    assert source['v']==actor['v'] and source['f']==actor['f']
    for i in (1,2,3):
        role=f'WIN_{i}'
        path='animations/'+role+'.bin'
        assert (DEST/path).read_bytes()==(stage.PARENT/path).read_bytes()
        actor['frames'].update({k:v for k,v in source['frames'].items() if k.startswith(role)})
    actor['lengths']={k:check.info['animations'][k]['report']['duration_ticks'] for k in ('IDLE','SELECTED','LOSS','WIN_1','WIN_2','WIN_3')}
    assert check.read(folder/'build.json')['sha256']==check.read(folder/'audio.json')['sha256']
    def data(p,kind):return 'data:'+kind+';base64,'+b64encode(p.read_bytes()).decode()
    page=(HERE/'index.html').read_text(encoding='utf8')
    page=page.replace('/*RASTER*/',(view.HERE/'draw.js').read_text(encoding='utf8'))
    page=page.replace('/*ACTOR*/',json.dumps(actor,separators=(',',':'),allow_nan=False))
    for k in ['portrait','portrait_flash','stock_icon_0','hud','series_logo']:
        page=page.replace('@@'+k+'@@',data(DEST/(k+'.png'),'image/png'))
    page=page.replace('@@call@@',data(folder/'Achilleas.wav','audio/wav'))
    (OUT/'index.html').write_text(page,encoding='utf8')

if __name__=='__main__' and len(sys.argv)>1:player(OUT/sys.argv[1])
