"""Reconstruct both models from the actual display lists and frame tracks."""
import os,sys,json,subprocess,struct
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from stage import ROOT,HOME,HERE,sha,write
from scripts.achilles.native_audit import display_triangles
from scripts.scorpion.audit_specials import worlds
from scripts.blitz_humanoid.animation import decode_tracks
DRAW=ROOT/'scripts/achilles/study/draw.js'
def read(f):return json.loads(f.read_bytes())
def mesh(pkg):
    info=read(pkg/'export-manifest.json')['model']
    raw=(pkg/'character.bin').read_bytes()
    f=[];vs={}
    for j,addr in info['display_offsets'].items():
        for tri in display_triangles(raw,addr):
            color=bytes(tri[0][1][:3]).hex()
            f.append([*[vs.setdefault((int(j),*p),len(vs)) for p,c in tri],color])
    assert len(f)==info['triangles']
    return dict(f=f,v=list(vs),frames={})
def motion(pkg,k):
    p=read(pkg/'profile.json')
    raw=(pkg/'animations'/(k+'.bin')).read_bytes()
    body=pkg.parent/'body'/(k+'.bin')
    if body.is_file():
        source=body.read_bytes()
        if source!=raw:
            from scripts.scorpion.air_layout import body_scripts
            from scripts.blitz_humanoid.animation import serialize_tracks
            prefix=ROOT/'extra_characters/_BaseHuman/roots'/(k+'.bin')
            parts=body_scripts(source)
            assert serialize_tracks({0:prefix.read_bytes(),**{j+1:parts[j] for j in range(25)}},26)==raw
        raw=source
    tr=decode_tracks(raw,26)
    n=tr[0].duration
    assert all(t.duration==n for t in tr.values())
    return np.array([worlds(tr,i,p) for i in range(n+1)])[:,:,:3]
def previous():
    base=HOME/'L5'
    if (base/'body').exists() and (base/'build.json').exists():
        info=read(base/'build.json')
        assert info['sha256']=='7f966c12f2d680f9d9d0a0910645e3d41deb0df6b05a7b29715eeaa56ff45e33'
        from stage import inputs
        assert info['files']==inputs(base/'Mises')
        return base/'Mises'
    return HOME/'prior'

def actors(pkg):
    old=previous()
    pair=[mesh(old),mesh(pkg)]
    for a,where in zip(pair,[old,pkg]):
        for f in sorted((where/'animations').glob('*.bin')):
            for t,frame in enumerate(motion(where,f.stem)):
                a['frames'][f.stem+str(t)]=frame.round(5).tolist()
    return pair
def render(pair,views,ss=2):
    req=[{k:val*ss if k in ('width','height','ground','scale') else val for k,val in item.items()} for item in views]
    data=[dict(a,frames={v['slot']:a['frames'][v['slot']] for v in views if v['id']==i}) for i,a in enumerate(pair)]
    buff=subprocess.run(['node','--v8-pool-size=1',str(DRAW)],input=json.dumps([data,req],separators=(',',':')).encode(),stdout=subprocess.PIPE,check=True).stdout
    cursor=0
    for r in req:
        w,h=r['width'],r['height']
        im=Image.frombytes('RGBA',(w,h),buff[cursor:cursor+w*h*4])
        cursor+=w*h*4
        yield im.resize((w//ss,h//ss),Image.Resampling.LANCZOS)
    assert cursor==len(buff)
def view(slot,ang=-73,id=1,w=300,h=306,g=287,sc=.38,offset=-40):
    return dict(id=id,slot=slot,angle=ang,width=w,height=h,ground=g,scale=sc,offset=offset,elevation=0,unlit=True)
def label(d,x,y,s,size=16,c='#efc471',font='arialbd.ttf'):
    d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/'+font,size),fill=c)
def compare(out,pair):
    im=Image.new('RGB',(1200,753),'#142537')
    d=ImageDraw.Draw(im)
    label(d,25,14,'Ludwig von Mises',38,'#fff4da','cambriab.ttf')
    label(d,920,34,out.name+'    /    PACKED MODEL',17)
    views=[]
    for col,(idx,name,k) in enumerate([(0,('L5' if 'RUN0' in pair[0]['frames'] else 'R48')+'   /   Match idle','IDLE0'),(1,'Seminar   /   Match idle','IDLE0'),(1,'The warning','IDLE88'),(1,'Selection','MENU_SELECTED22')]):
        x=col*300
        d.rectangle((x+2,70,x+297,747),fill=('#243445' if col==0 else '#253e4a'))
        label(d,x+17,83,name)
        for row,a in enumerate([0,-90]):
            d.line((x+4,393+row*316,x+296,393+row*316),fill='#54747a')
            views.append(view(k,a,idx,sc=.34,offset=0 if a==0 else -82))
    for i,frame in enumerate(render(pair,views)):im.paste(frame,(i//2*300,106+i%2*316),frame)
    im.save(out/'comparison.png')
if __name__=='__main__':
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    out=HOME/sys.argv[1];pkg=out/'Mises'
    pair=actors(pkg)
    compare(out,pair)
