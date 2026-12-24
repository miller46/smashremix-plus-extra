"""Compare the installed special casts and their owned effects at equal scale."""
from build import *
import math
from PIL import Image,ImageDraw,ImageFont
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
d=ROOT/'artifacts/drmundo/embers/M09'
old=ROOT/'artifacts/drmundo/grapple/M08b'
model=OUT/'M04'
read=lambda f:json.loads(f.read_bytes())
baseline=read(old/'build.json')['inputs']
for k in ['character.bin','bonesaw.bin','profile.json','animations/BONESAW_GROUND.bin',
          'animations/BONESAW_AIR.bin','animations/DOSAGE_GROUND.bin','animations/DOSAGE_AIR.bin']:
    assert baseline[k]==digest(ROOT/'extra_characters/DrMundo'/k)==read(model/'build.json')['inputs'][k]
actor=read(model/'actor.json')
actor['embers']=read(d/'fire.json')
actor['roll']={'old':{},'new':{}}
for n,s in ((1,'right'),(-1,'left')):
    actor['roll']['old'][s]=[[0,0,0 if n==1 else math.pi]]*71
    actor['roll']['new'][s]=[[math.pi/20*math.sin(k*math.pi/8),math.pi if n<0 else 0,
        -n*math.radians(3+20*k)] for k in range(71)]
if (d/'rotation.json').exists():actor['roll']['new']=read(d/'rotation.json')
idle=read(old/'actor.json')['motion']['newIDLE']
tracks={}
for slot in ('BONESAW_GROUND','BONESAW_AIR','DOSAGE_GROUND','DOSAGE_AIR'):
    poses=actor['motion']['new'+slot]
    if slot=='DOSAGE_GROUND':poses=poses[:22]+idle+idle[1:21]
    for p in ['new','old']:tracks[p+slot]=poses
actor['motion']=tracks
actor.pop('pulse',None)
def render(views):
    raw=subprocess.run(['node','--v8-pool-size=1',str(HERE/'draw.js')],input=json.dumps([actor,views],separators=(',',':')).encode(),stdout=subprocess.PIPE,check=True).stdout
    at=0
    for v in views:
        w,h=v['W'],v['H']
        yield Image.frombytes('RGBA',(w,h),raw[at:at+4*w*h])
        at+=4*w*h
    assert at==len(raw)
def cfg(slot,t,old=False,face=1,size=1):
    blade=slot.startswith('BONESAW')
    return dict(slot=slot,t=t,base=old,W=round(390*size),H=round(251*size),
       center=(540 if blade else 0)*face,angle=-89*face,scale=(.165 if blade else .223)*size,ground=round(230*size))
def sheet():
    views=[cfg(slot,t,old,face,.8) for slot,frames in [('DOSAGE_GROUND',[8,11,14,17,30]),('BONESAW_GROUND',[13,14,17,20,25])]
        for old,face in [(True,1),(False,1),(False,-1)] for t in frames]
    w,h=views[0]['W'],views[0]['H']
    im=Image.new('RGB',(5*w,6*h),'#1C1B2A')
    pen=ImageDraw.Draw(im)
    for i,p in enumerate(render(views)):
        x=i%5*w;y=i//5*h
        im.paste(p,(x,y),p)
        pen.text((x+6,y+4),('M08b' if views[i]['base'] else 'M09')+'  '+str(views[i]['t']),fill='#e3dfef')
    im.save(d/'compare.png')
sheet()
if 'draft' in sys.argv:sys.exit()
assert (d/'rotation.json').exists()
assert read(d/'checks.json')['sha256']==read(d/'build.json')['sha256']
html=(HERE/'embers.html').read_text(encoding='utf8')
html=html.replace('/* RASTER */',(HERE/'draw.js').read_text(encoding='utf8'))
html=html.replace('/* DATA */',json.dumps(actor,separators=(',',':')))
(d/'index.html').write_text(html,encoding='utf8')
font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',17)
small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15)
frames=[]
for slot,n,title in [('BONESAW_GROUND',46,'Infected Cleaver'),('DOSAGE_GROUND',68,'Burning Agony')]:
    views=[cfg(slot,t,old) for t in range(n) for old in (True,False)]
    pictures=iter(render(views))
    for t in range(n):
        im=Image.new('RGB',(784,320),'#14131f')
        pen=ImageDraw.Draw(im)
        for x,label,col in [(0,'M08b','#d1c8dc'),(394,'M09','#ceff99')]:
            pen.text((x+14,7),label,font=font,fill=col)
            pen.rectangle((x,36,x+389,286),fill='#29253a')
            pen.line((x,266,x+389,266),fill='#514761')
            fg=next(pictures)
            im.paste(fg,(x,36),fg)
        pen.text((768,8),title+'   /   ½×',font=font,fill='#f6efff',anchor='ra')
        pen.text((14,292),'DR. MUNDO    /    Effect preview    ·    Earlier layering reconstructed from playtest feedback',font=small,fill='#c4b9db')
        frames.append(im)
frames[0].save(d/'reel.gif',save_all=True,append_images=frames[1:],loop=0,optimize=False,
    duration=[(30,40,30)[i%3] for i in range(len(frames))])
with Image.open(d/'reel.gif') as gif:assert gif.n_frames==len(frames)
print('Reel frames',len(frames))
