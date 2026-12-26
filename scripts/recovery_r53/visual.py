"""Compare the last daily build with this one at the same camera and ticks."""
from build import ROOT, BASE, D, E, C, HERE, b, read, digest, write
from scripts.polish_r51.review import mesh, floats, pose, R, decode_tracks
from PIL import Image, ImageDraw
from pathlib import Path
import sys, subprocess, json, struct
import numpy as np

ORIG = BASE/'workspace/extra_characters'
DEST = D/'review'
ROLES = {'Scorpion': ('JAB_1','JAB_2'), 'Achilles':('JAB_2',),
         'Kamek':('IDLE','MENU_SELECTED','USP_AIR','USP_GROUND')}


def draw(name):
    jobs = ROLES.get(name) or [Path(k).stem for k in read(C/'r53.json')[name] if k.endswith('.bin')]
    if name in ('Kamek','Gyarados'):
        sys.path.insert(0,str(ROOT/'scripts'/('kamek' if name=='Kamek' else 'gyarados/stadium')))
        import view
        assert digest(view.PKG/'character.bin')==digest(E/name/'character.bin')
        model=view.model()
        js=view.js
    else:
        model,_=mesh((E/name/'character.bin').read_bytes())
        js=R
    assert digest(E/name/'character.bin')==digest(ORIG/name/'character.bin')
    w,h,ground,scale={'Scorpion':(264,186,173,.233),'Achilles':(290,200,178,.153),
                      'Gyarados':(280,230,179,.064),'Kamek':(250,245,183,.17)}[name]
    for key in jobs:
        actors=[]
        angle=-90 if key!='MENU_SELECTED' else 0
        for version,source in enumerate((ORIG,E)):
            tracks=decode_tracks((source/name/'animations'/(key+'.bin')).read_bytes(),26)
            world=np.array([pose(tracks,t) for t in range(tracks[0].duration+1)])
            if name=='Gyarados':
                world[:,[13,14,20]]=0
            if name=='Kamek':
                world[:,13]=0
                if not key.startswith('USP'): world[:,14]=0
            factor={'Kamek':(.92 if version else 1.05),'Gyarados':1.5}.get(name,1.05)
            actors.append(dict(mesh=dict(model,scale=factor),clips={key:dict(n=len(world),world=floats(world))}))
        cfg=dict(width=w,height=h,ground=ground,scale=scale,actors=actors)
        ends=[a['clips'][key]['n']-1 for a in actors]
        calls=[(i,key,min(t,ends[i]),angle) for t in range(max(ends)+1) for i in range(2)]
        raw=subprocess.check_output(['node',js],input=(json.dumps(cfg)+'\n'+json.dumps(calls)).encode())
        frames=[]
        for t in range(max(ends)+1):
            frame=Image.new('RGB',(w*2,h+20),'#111922')
            for i in range(2):
                at=(2*t+i)*w*h*4
                frame.paste(Image.frombytes('RGBA',(w,h),raw[at:at+w*h*4]),(i*w,20))
                ImageDraw.Draw(frame).text((i*w+6,3),f'R{52+i}   {key}   {min(t,ends[i])}',fill='#f7f7fc')
            frames.append(frame)
        dest=DEST/f'{name}-{key}'
        ticks=np.linspace(0,len(frames)-1,6).round().astype(int)
        if key.startswith('JAB'):ticks=[0,2,4,6,8,12]
        sheet=Image.new('RGB',(4*w,(h+20)*3))
        for i,t in enumerate(ticks):
            sheet.paste(frames[t],(i%2*2*w,i//2*(h+20)))
        sheet.save(dest.with_suffix('.png'))
        # A lossless atlas also supports single-tick stepping. Browser GIF
        # players often replace 10 ms delays with much longer intervals.
        atlas=Image.new('RGB',(w*2*8,(h+20)*((len(frames)+7)//8)))
        for i,frame in enumerate(frames):
            atlas.paste(frame,(i%8*2*w,i//8*(h+20)))
        atlas.save(dest.with_suffix('.frames.png'))
        write(dest.with_suffix('.json'),dict(name=name,move=key,width=2*w,height=h+20,
                                             ends=ends,file=dest.name))
        frames[0].save(dest.with_suffix('.gif'),save_all=True,append_images=frames[1:],
                       loop=0,duration=[20,10,20]*((len(frames)+2)//3))
        print(key,ends)


def presentation():
    DEST.mkdir(exist_ok=True)
    # The two actual stock tiles, all pixels and transparent margins, plus
    # the exact triangles emitted for Kamek's spell.
    sheet=Image.new('RGB',(620,260),'#1b2330')
    pen=ImageDraw.Draw(sheet)
    for i,path in enumerate((BASE,D)):
        x=i*310
        pen.text((x+16,12),f'R{52+i}    HUD and spell',fill='white')
        im=Image.open(path/'hud/Gengar/stock_icon_0.png').convert('RGBA')
        bounds=(2,3,14,13) if i else (0,0,16,16)
        for k in range(8):
            tile=Image.open(path/f'hud/Gengar/stock_icon_{k}.png').convert('RGBA')
            assert tile.size==(16,16) and tile.getbbox()==bounds
        for k in range(3):
            sheet.paste(im,(x+22+18*k,46),im)
        im=im.resize((112,112),Image.Resampling.NEAREST)
        sheet.paste(im,(x+16,98),im)
        blob=(path/'workspace/extra_characters/Kamek/glyph.bin').read_bytes()
        for off in range(64,struct.unpack_from('>H',blob,2)[0]*4,48):
            pts=[struct.unpack_from('>hh',blob,off+16*j) for j in range(3)]
            pen.polygon([(x+215+a*.54,145-b*.54) for a,b in pts],fill=tuple(blob[off+12:off+15]))
    sheet.save(DEST/'hud-spell.png')


def viewer():
    data=[read(p) for p in sorted(DEST.glob('*-*.json'))]
    assert len(data)==30
    html=(HERE/'review.html').read_text(encoding='utf8').replace('/* clips */',json.dumps(data))
    (DEST/'index.html').write_text(html,encoding='utf8')
    write(DEST/'receipt.json',dict(rom=read(C/'build.json')['rom_sha256'],
        parent=read(BASE/'candidate/qualification.json')['rom'],clips=data))


if __name__=='__main__':
    b.lease()
    DEST.mkdir(exist_ok=True)
    if len(sys.argv)>1:
        draw(sys.argv[1])
    else:
        for n in [*ROLES,'Gyarados']:
            subprocess.run([sys.executable,'-B',__file__,n],check=True)
        presentation()
        viewer()
