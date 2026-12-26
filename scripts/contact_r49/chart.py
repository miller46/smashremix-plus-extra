"""Plot side-view joint paths and contact volumes, using identical R48/R49 framing."""
import sys,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from pose import POSES,PARENT,decode_tracks,world
D=ROOT/'artifacts/contact-r49'
build=D/sys.argv[1]
roster=json.loads((ROOT/'artifacts/landing-r48/Dragonite/roster.json').read_bytes())
cases=[('SubZero','JAB_1'),('DrMundo','JAB_1'),('Scorpion','JAB_1'),('Skellington','JAB1'),('Boris','UTILT'),('Boris','USMASH')]
cases.extend((n,s) for n,clips in POSES.items() for s in clips if (n,s) not in cases)
data=[]
for folder in (ROOT/'artifacts/landing-r48',build):
    reach=json.loads((D/f'reach-{folder.name}.json').read_bytes())
    pack=folder/'workspace/extra_characters'
    version=[]
    for name,clip in cases:
        key={'UTILT':'ut','USMASH':'us','DASH_ATTACK':'dash','LEDGE_QUICK2':'ledgeQ',
             'LEDGE_SLOW2':'ledgeS'}.get(clip,clip.lower().replace('_',''))
        result=reach[name.upper()][key]
        tracks=decode_tracks((pack/name/'animations'/(clip+'.bin')).read_bytes(),26)
        frames=[]
        for t in range(tracks[0].duration+1):
            m=world(tracks,t)
            pts=[(m[i][:3,3]*roster[name.upper()]['scale']).round(1).tolist() for i in range(4,29)]
            frames.append([pts,[v[1:] for v in result['volumes'] if v[0]==t]])
        version.append(frames)
    data.append(version)
def font(sz):
    return ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',sz)

def picture(draw,x,y,pts,hits,enemy):
    def xy(p):
        return (x+90+p[2]*.17,y+260-p[1]*.17)
    draw.line((x+12,y+260,x+202,y+260),fill='#46546a')
    for i,parent in enumerate(PARENT[:25]):
        if parent is None or i+4 in (17,18):continue
        draw.line([xy(pts[i]),xy(pts[parent-4])],fill='#adbfd5',width=4)
    a,b=xy(pts[8])
    draw.ellipse((a-11,b-15,a+11,b+7),fill='#adbfd5')
    for h in enemy:
        a,b=xy(h)
        r=h[3]*.17
        draw.ellipse((a-r,b-r,a+r,b+r),fill='#46dec72b',outline='#46dec7')
    for h in hits:
        a,b=xy(h)
        r=h[3]*.17
        draw.ellipse((a-r,b-r,a+r,b+r),fill='#ffac5444',outline='#ffac54',width=2)
for first in range(0,len(cases),6):
    rows=cases[first:first+6]
    im=Image.new('RGB',(1290,92+293*len(rows)),'#101a28')
    draw=ImageDraw.Draw(im,'RGBA')
    draw.text((24,16),'R48 and R49    /    Contact timing',fill='white',font=font(24))
    draw.text((24,54),'Orange shows active strike volumes. Green shows the standing target. Side projections omit depth. All panels share one scale.',fill='#b0c6df',font=font(15))
    for i,(name,clip) in enumerate(rows,first):
        who='MARIO' if name in ('SubZero','DrMundo') else 'KIRBY'
        victim=[[a,h,roster[name.upper()]['jostle']+roster[who]['jostle']-z,r] for a,h,z,r in roster[who]['frames'][0]]
        on,off=[fn(t for t,(pts,hits) in enumerate(data[1][i]) if hits) for fn in (min,max)]
        y=92+(i-first)*293
        draw.text((22,y+116),name,fill='white',font=font(18))
        draw.text((22,y+144),clip.replace('_',' '),fill='#ffac54',font=font(15))
        draw.text((22,y+167),'vs '+who.title(),fill='#46dec7',font=font(15))
        for j,(v,t) in enumerate([(0,on),(1,on-2),(1,on),(1,(on+off+1)//2),(1,off)]):
            x=165+j*222
            picture(draw,x,y,*data[v][i][t],victim)
            draw.text((x+48,y+4),f'R{48+v}   /   frame {t}',fill='#d4deec',font=font(15))
    im.save(build/('poses-'+str(first//6+1)+'.png'))
