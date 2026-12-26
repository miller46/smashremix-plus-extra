"""Offline side-by-side player. Sample the prior ROM, including its inherited movement."""
from pathlib import Path
import base64,json,os,subprocess,sys,struct
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human')]
from scripts.rodman.foundation import review as R,audit as A
from scripts.subzero.rotation_cubic_v1 import FT,BITS
from scripts.rodman.finish.colors import COLORS

HERE=Path(__file__).resolve().parent
def comparison(data,pkg):
    old=R.D/'P5'
    if not (old/'build.json').exists():return []
    info=R.read(old/'build.json')
    path=old/info['rom']
    assert A.sha(path)==info['rom_sha256']
    rom=A.CssRom(path)
    base=A.symbols(old/'logfile.log')['Character.RODMAN_character_struct']
    table=A.compiled_file_table(rom)
    joints=R.read(pkg/'profile.json')['joints']
    prior=data['actors'][0]['clips']
    ids=dict(DASH=15,RUN=16,RUN_BRAKE=17,RUN_TURN=19,JUMP_SQUAT=20,JUMP_F=22,JUMP_B=23,
             AIR_JUMP_F=24,AIR_JUMP_B=25,FALL=26,FALL_AERIAL=27,LANDING_LIGHT=31,LANDING_HEAVY=32,
             FTILT_HIGH=193,FTILT=195,FTILT_LOW=197,UTILT=199,DTILT=201,DASH_ATTACK=192,
             FSMASH=204,USMASH=207,DSMASH=208,GRAB=166,GRAB_PULL=167,THROW_F=169,THROW_B=170,TAUNT=189,
             TEETER=35,TEETER_START=36,CLIFF_CATCH=84,CLIFF_WAIT=85)
    for i,k in enumerate(['NAIR','FAIR','BAIR','UAIR','DAIR'],209):
        ids[k]=i
        ids['LANDING_'+k]=i+5
    for i,k in enumerate(('HIGH','MID','LOW','AIR')):
        for j in range(1,4):ids[f'HURT_{k}_{j}']=36+3*i+j
    saved=[]
    for name,action in ids.items():
        row=rom.word(base+0x64)+12*(rom.word(0x80128DD8+20*action)>>22)
        number=rom.word(row)
        flags=rom.word(row+8)
        if not 0<number<0x1100:continue
        raw=bytes(table[number].extract('data'))
        ptrs,_=FT.pointer_array(raw,FT.first_pointer_head(raw))
        start=1 if flags&0xc0000000 else 0
        if len(ptrs)<25+start:continue
        info={}
        end=FT.simulate16(raw,next(p for p in ptrs if p is not None),174,info=info,stop=True)[1]
        if not end:continue
        mats=[]
        for j,ptr in zip(joints,ptrs[start:start+25]):
            curve=FT.simulate16(raw,ptr,end+1)[0] if ptr is not None else [{}]*(end+1)
            bind=j['bind_local']
            defaults=bind['rotation_radians']+bind['translation']+bind['scale']
            samples=[]
            for tick in curve:
                a=[tick.get(i,v) for i,v in zip(BITS,defaults)]
                m=np.eye(4)
                m[:3,:3]=R.MF.rot_zyx(*a[:3])@np.diag(a[6:])
                m[:3,3]=a[3:6]
                samples.append(m)
            local=np.array(samples)
            mats.append(local if j['parent'] is None else mats[j['parent']]@local)
        prior[name]=dict(n=end+1,loop=bool(info.get('looped')),world=R.floats(np.stack(mats,axis=1)[:,:,:3]))
        saved.append((name,number,end,hex(flags)))
    return saved

def publish(out):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    pkg=out/'Rodman'
    data=R.read(out/'actors.json')
    actors=data['actors']
    from scripts.rodman.finish.reel import make
    make(out,actors)
    data['phase']=R.read(pkg/'court.json')['phase']
    live=data['phase']==6
    data['control']='P8b' if live else 'P5'
    comparison_data=sorted(actors[0]['clips']) if live else comparison(data,pkg)
    A.write(out/'comparison.json',comparison_data)
    heads=R.read(out/'heads.json')
    data.update(width=440,height=404,ground=359,scale=.39,colors=COLORS,version=out.name,
                markers={k:dict(v['markers']) for k,v in R.read(pkg/'foundation.json')['clips'].items()})
    # A single copy of the matrix stream drives every immutable color atlas.
    palettes=[]
    roster=[actors[1]]
    for head in heads[1:]:
        actor,_=R.avatar(pkg,head=head,bodies=out/'bodies')
        assert actor['mesh']['verts']==actors[1]['mesh']['verts']
        roster.append(actor)
    for actor in roster:palettes.append(actor['mesh']['atlas'])
    data['palettes']=palettes
    sheets(out,actors,roster)
    data['arc']=R.read(out/'arc.json')
    actors.append(R.read(out/'pair.json'))
    page=(HERE/'player.html').read_text(encoding='utf-8-sig')
    if live:
        page=page.replace('>P5<','>P8b<').replace('<a href="comparison.png">P5 comparison</a><a href="paint.png">Contact sheets</a>',
            '<a href="slam.png">Down B</a><a href="grip.png">Ball</a><a href="jab.png">Jabs</a>'
            '<a href="fall.png">Descent</a><a href="lettering.png">Old name</a><a href="names.png">Roster names</a>')
    render_page(out,page,data,len(comparison_data))

def sheets(out,actors,roster):
    pkg=out/'Rodman'
    frames=R.render(roster,[(i,'MENU_WAIT',0,-12) for i in range(6)],156,260,.322,248)
    sheet=Image.new('RGB',(936,324),'#101822')
    d=ImageDraw.Draw(sheet)
    for i,im in enumerate(frames):
        sheet.paste(im,(156*i,0))
        x=156*i+27
        d.text((x+35,279),COLORS[i],fill='#fafafa')
        icon=Image.open(pkg/f'stock_icon_{i}.png').resize((24,30),Image.Resampling.NEAREST)
        sheet.paste(icon,(x,268),icon)
    sheet.save(out/'roster.png')
    selections=[('RUN',5),('DASH_ATTACK',8),('USMASH',15),('FAIR',12),('TAUNT',19)]
    control='P5'
    if R.read(pkg/'court.json')['phase']==6:
        control='P8b'
        selections=[('JAB_1',5),('JAB_3',10),('JUMP_F',17),('FALL',9),('FALL_SPECIAL',12)]
    shots=[(i,k,min(t,actors[i]['clips'][k]['n']-1),-70) for i in (0,1) for k,t in selections]
    imgs=R.render(actors,shots,212,248,.232,224)
    strip=Image.new('RGB',(1060,496),'#101822')
    for i,(img,shot) in enumerate(zip(imgs,shots)):
        ImageDraw.Draw(img).text((8,7),f"{control if not shot[0] else out.name}    {shot[1]}    {shot[2]}",fill='#C8F1CA')
        strip.paste(img,(212*(i%5),248*(i//5)))
    strip.save(out/'comparison.png')

def render_page(out,page,data,count):
    actors=data['actors']
    js=R.RASTER.read_text()
    page=page.replace('@@CONTROLS@@',(HERE/'controls.js').read_text(encoding='utf-8-sig')).replace('@@ENGINE@@',js).replace('@@DATA@@',json.dumps(data,separators=(',',':'))).replace('@@BUILD@@',out.name)
    (out/'index.html').write_text(page,encoding='utf8')
    script=page.split('<script>')[1].split('</script>')[0]
    subprocess.run(['node','--check','-'],input=script.encode(),check=True)
    subprocess.run(['node',str(HERE/'preview-test.js'),str(out/'index.html')],check=True)
    print('Review',len(actors[1]['clips']),count,'inherited comparisons',len(page))
if __name__=='__main__':publish(R.D/sys.argv[1])
