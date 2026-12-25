"""Local comparison, including the archived defensive study when present."""
from pathlib import Path
import sys
import os
import json
from PIL import Image,ImageFont,ImageDraw,ImageOps
from review import D, OLD, RASTER, avatar, render, read, encoded

HERE=Path(__file__).resolve().parent
STUDY=D.parent/'defensive-crouch-source33-v7/matched-export-v2'

def publish(out):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    data=read(out/'actors.json')
    actors=data['actors']
    if (out/'Rodman/rebound.asm').exists():
        data['arc']=read(out/'arc.json')
        template(out,data)
        return
    lines=[('R48    /    MATCH IDLE',0,'IDLE',0)]
    if STUDY.is_dir():
        for f in ['character.bin','main.bin']:
            assert (STUDY/f).read_bytes()==(OLD/f).read_bytes()
        old,_=avatar(STUDY,profile_path=OLD/'profile.json')
        old['clips']={new:old['clips'][k] for new,k in [('CROUCH','CROUCH_DOWN'),
            ('CROUCH_IDLE','CROUCH_WAIT'),('CROUCH_END','CROUCH_UP')]}
        actors.append(old)
        lines.append(('V7    /    HELD CROUCH',4,'CROUCH_IDLE',9))
    lines.extend([(out.name+'    /    MATCH IDLE',1,'IDLE',0),(out.name+'    /    HELD CROUCH',1,'CROUCH_IDLE',9)])
    shots=[(a,k,t,angle) for _,a,k,t in lines for angle in (0,-46,-90,90)]
    w,h=202,230
    pictures=render(actors,shots,w,h,.303)
    board=Image.new('RGB',(4*w+212,len(lines)*h),'#101720')
    pen=ImageDraw.Draw(board)
    def font(size):
        font_path=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/arialbd.ttf'
        return ImageFont.truetype(str(font_path),size) if font_path.is_file() else ImageFont.load_default()
    for i,(name,a,k,t) in enumerate(lines):
        x,y=22,i*h+81
        pen.text((x,y),name.split()[0],font=font(35),fill='#c3fa70' if a==1 else '#f5f5ef')
        pen.text((x,y+48),name.split('/')[1].strip(),font=font(14),fill='#a6b5cd')
        for j in range(4):
            im=pictures[4*i+j]
            if j==3:im=ImageOps.grayscale(im).convert('RGB')
            board.paste(im,(212+j*w,i*h))
        pen.line([(0,i*h),(board.width,i*h)],fill='#344056')
    board.save(out/'compare.png')
    template(out,data)

def template(out,data):
    html=(HERE/'viewer.html').read_text(encoding='utf8')
    for tag,value in [('VERSION',out.name),('RASTER',RASTER.read_text(encoding='utf8')),
                      ('SOURCE',json.dumps(data,separators=(',',':'))),
                      ('PORTRAIT',encoded((out/'Rodman/portrait.png').read_bytes()))]:
        html=html.replace('@@'+tag+'@@',value)
    (out/'index.html').write_text(html,encoding='utf8')
    print(out/'index.html')

if __name__=='__main__':publish(D/sys.argv[1])
