"""Install Kamek's matched resources and fighter-local dispatch."""
from body import *
import shutil,wave
from scripts.blitz_humanoid.profile import chain,target
from scripts.drmundo.signature_data import projectile_bytes
from scripts.blitz.projectile import LAYOUT
from view import actor,raster,Image,ImageDraw
lease()
def save(name,text):
    (PKG/name).write_text(text.strip()+'\n',encoding='utf8')
def resource():
    # Preserve the native ninth guard pointer and the appender's extra file slot.
    b=bytearray((ABI/'main.bin').read_bytes())
    src=(OUT/'base.bin').read_bytes()
    attr=profile['engine']['attribute_offset']
    for row in (*profile['visuals']['model_variants'],*profile['visuals']['electric_skeleton_displays']):
        i=row['field']+2;b[i:i+2]=src[i:i+2]
    g=read(OUT/'guard.json')
    assert g['profile_sha256']==sha(PKG/'profile.json')==read(OUT/'bank.json')['profile_sha256']
    for i,offset in enumerate(g['new_main_guard_pointer_targets']):
        struct.pack_into('>H',b,attr+0x2da+i*4,offset//4)
    for i,box in enumerate(read(ABI/'classic-integration.json')['body_hurtboxes']):
        j=box['engine_joint']-4
        delta,width={1:([0,-30,0],[255,210,213]),2:([0,40,0],[244,230,216]),8:([0,83,46],[220,208,240])}.get(j,([0,0,0],[110,100,108]))
        if j in (4,5,10,11,16,17,21,22):delta=(xyz[j+1]-xyz[j])*.5
        struct.pack_into('>6f',b,attr+0x110+i*36,*(np.array(delta)@R[j]),*width)
    (PKG/'main.bin').write_bytes(b)
    for name in ['main_reqlist.txt','character_reqlist.txt']:
        shutil.copyfile(ABI/name,PKG/name)
    for name in ['main','character']:
        data=(PKG/(name+'.bin')).read_bytes()
        desc=profile['donor'][name]
        assert len(chain(data,desc['resource_head']))==len((PKG/(name+'_reqlist.txt')).read_text().splitlines())-1
        assert all(target(data,i)<len(data) for i in chain(data,desc['table_head']))
def glyph():
    tris=[]
    for count,px,py,r,angle,color in [(3,0,53,60,90,(255,74,126)),(4,-57,-34,55,45,(255,227,64)),(12,55,-32,48,0,(52,230,255))]:
        for outer,inner,z,rgba in [(r+4,r-23,0,(*[int(v*.44) for v in color],255)),(r,r-18,3,(*color,255)),(r-3,r-7,6,(255,254,232,255))]:
            def vert(i,radius):
                a=angle*pi/180+i*2*pi/count
                return ((round(px+cos(a)*radius),round(py+sin(a)*radius),z),rgba)
            for i in range(count):
                a,b,c,d=vert(i,outer),vert(i+1,outer),vert(i+1,inner),vert(i,inner)
                tris.extend([(a,b,c),(a,c,d)])
    payload=bytearray(projectile_bytes(dict(triangles=tris)))
    from scripts.drmundo.signature_data import HITBOX
    h=dict(HITBOX,size=240,damage=9,angle=42,element=2,knockback_base=29,knockback_scale=68)
    for i,fields in enumerate(LAYOUT):
        bits=32;word=0
        for name,width in fields:
            bits-=width;word|=h[name]<<bits
        struct.pack_into('>I',payload,0x24+4*i,word)
    (PKG/'glyph.bin').write_bytes(payload)
    write(OUT/'spell.json',tris)
def sound():
    (PKG/'sounds').mkdir(exist_ok=True)
    if not (OUT/'magic.wav').is_file():
        # A fresh checkout already contains the edited clip.
        assert (PKG/'sounds/glyph.wav').is_file()
        return
    with wave.open(str(OUT/'magic.wav')) as f:
        assert f.getsampwidth()==2
        data=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,f.getnchannels()).mean(axis=1)
        pcm=np.interp(np.arange(0,len(data),f.getframerate()/16000),np.arange(len(data)),data)
    a,b=np.flatnonzero(abs(pcm)>max(abs(pcm))*.02)[[0,-1]]
    pcm=pcm[max(0,a-80):b+500];pcm=pcm*21900/max(abs(pcm))
    pcm[-240:]*=np.linspace(1,0,240)
    with wave.open(str(PKG/'sounds/glyph.wav'),'wb') as f:
        f.setparams((1,2,16000,0,'NONE',''));f.writeframes(pcm.astype('<i2').tobytes())
def icons():
    im=raster([actor()],[(0,'rest',0,-22)],512,.68,.94)[0]
    arr=np.array(im);mask=(arr[:,:,0]+0.0>55)|(arr[:,:,2]>95)
    pic=im.convert('RGBA');pic.putalpha(Image.fromarray(mask.astype('uint8')*255))
    art=pic.crop((151,57,405,311))
    for name,crop,size in [('portrait',art,(32,32)),('portrait_flash',art,(32,32)),('hud',pic.crop((135,88,414,274)),(30,20)),('stock_icon_0',pic.crop((173,55,383,317)),(8,10))]:
        img=crop.resize(size,Image.Resampling.LANCZOS)
        if name=='stock_icon_0':
            colors={'#':'#141437','B':'#1065be','C':'#2cbcff','W':'#fffaff','G':'#8fdffe','Y':'#ffbd2e','T':'#cc7420'}
            img=Image.new('RGBA',size)
            for y,row in enumerate(('..#.....','..CB#...','..CBB#..','.CBBBB#.','.WWWWWW#','W##Y##W#','#WG#WG##','#GG#GGY#','.YYYYYY#','..TWWT..')):
                for x,c in enumerate(row):
                    if c in colors:ImageDraw.Draw(img).point((x,y),fill=colors[c])
        img.save(PKG/(name+'.png'))
def dispatch():
    # Kamek owns his assembly, including the projectile stack frame and native callbacks.
    # Refresh only the generated hold keyframes between these labels.
    path=PKG/'KamekGrabs.asm'
    source=path.read_text()
    first=source.index('    inspection:')
    last=source.index('    scope pull_main_',first)
    table=''.join('    dw '+','.join('0x'+struct.pack('>f',f).hex() for f in row)+'\n' for row in read(OUT/'hold.json'))
    save(path.name,source[:first]+'    inspection:\n'+table+source[last:])
    shutil.copyfile(OUT/'announcer.aifc',PKG/'sounds/announcer.aifc')
resource();glyph();sound();icons();dispatch()
from combat import generate
for name,text in generate(read(PKG/'animation_sources.json')['bindings']):save(name,text)
import costumes
costumes.generate()
