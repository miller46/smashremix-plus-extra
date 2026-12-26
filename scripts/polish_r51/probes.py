"""Candidate-only checks. Use the acquired heavy lease through run.py."""
import inspect,sys,re,json,struct,math,hashlib
from types import SimpleNamespace
from pathlib import Path
import numpy as np
from builder import ROOT, DEST, OUT, W, ROM, read, write, digest
from tests.test_css_preview_runtime import CssRom
from tests.css_native_files import compiled_file_table
from tests.blitz_mips import symbols,Mips,float_word

E=W/'extra_characters'
R=OUT/ROM
S=OUT/'symbols.log'


def spin(image,L):
    cases=0
    oid=image.fighter_id(L['Character.BORIS_character_struct'])
    assert image.word(L['CharacterSelect.selection_action_table']+4*oid)==0x10004
    for off in [0x132c1c,0x142cac,0x13d170,0x14a048]:
        for confirm in [0,1]:
            pos=off+(0 if confirm else 0xb8)
            target=L['BorisPreview.'+('confirm_' if confirm else 'hold_')]
            assert struct.unpack_from('>I',image.data,pos)[0]==(0xc000000|((target&0xfffffff)>>2))
            for k in [oid,0,oid+1,131]:
                for yaw in (0.,.5,math.pi,6.26):
                    c=Mips(image)
                    actor,fp,node=0x81000000,0x81000100,0x81000300
                    c.map(actor,bytes(0x800))
                    c.write(actor+0x84,fp)
                    c.write(actor+0x74,node)
                    c.write(fp+8,k)
                    c.r[2]=node
                    c.float_at(node+0x34,yaw)
                    c.f[6]=float_word(yaw+.035)
                    c.run(target,a0=actor)
                    expect=0 if k==oid else yaw+(0 if confirm else .035)
                    assert abs(c.float_at(node+0x34)-expect)<1e-5
                    if confirm: assert c.f[0]==float_word(expect)
                    assert c.r[2]==node
                    cases+=1
    return cases


def artwork(image,L,table):
    import yaml
    from PIL import Image
    from smashremix_extra.character import hud_icons as h
    from emblems import icons
    results={}
    panels=[]
    for name in [n for n,_ in icons()]+['Gengar']:
        pkg=E/name
        cfg=yaml.safe_load((pkg/'config.yaml').read_bytes())
        src=(pkg/'main.bin').read_bytes()
        hdr=h.HudIcons(src,*(int(x,16) for x in cfg['offsets']['main']),
                       (pkg/'main_reqlist.txt').read_text().splitlines(True))
        assert hdr.ok, hdr.reason
        base=L['Character.'+name.upper()+'_character_struct']
        main,body=[bytes(table[image.word(base+o)].extract('data')) for o in (0,12)]
        assert body==(W/'build/extra_characters'/name/'character.bin').read_bytes()
        folder=DEST/'hud'/name
        # The R50 compiled files are the exact comparison, including
        # its original costume palette table.
        prior=DEST.parent/'roster-r50/workspace/build/extra_characters'/name
        if prior.is_dir():
            h.extract(hdr,(prior/'character.bin').read_bytes(),folder/'R50',1)
            icon='stock_icon_0.png' if name=='Gengar' else 'hud.png'
            panels.append(f'<tr><th>{name}</th><td><img src="{name}/R50/{icon}"></td>'
                          f'<td><img src="{name}/{icon}"></td><td><img class="native" src="{name}/{icon}"></td></tr>')
        count=cfg.get('num_costumes',8)
        luts=None
        if name=='Gengar':
            start=h._target(main,hdr.ftsprites+4)
            luts=[h._target(body,start+4*i) for i in range(count)]
        h.extract(hdr,body,folder,count,luts)
        if name=='Gengar':
            ref=Image.open(pkg/'stock_icon.png').convert('RGBA')
            for i in range(count):
                pic=Image.open(folder/f'stock_icon_{i}.png').convert('RGBA')
                assert ref.size==pic.size
                for xy in np.ndindex(pic.size):
                    a,b=ref.getpixel(xy),pic.getpixel(xy)
                    assert (a[3]<128 and b[3]==0) or (a[3]>=128 and b[3]==255 and max(abs(x-y) for x,y in zip(a,b))<=8)
            results[name]=dict(costumes=count,hash=digest(folder/'stock_icon_0.png'))
        else:
            pic=Image.open(folder/'hud.png')
            pix=np.asarray(pic)[:,:,3]
            target=np.array(Image.open(pkg/'hud.png').convert('L'))
            assert np.max(abs(pix.astype(float)-target))<=9
            results[name]=dict(hash=digest(folder/'hud.png'))
    assert len({row['hash'] for row in results.values()})==6
    if panels:
        (DEST/'hud/index.html').write_text("""<meta charset=utf-8><title>HUD review</title>
<style>body{background:#111a27;color:#f7fbff;font:16px system-ui}table{margin:auto;text-align:center;border-spacing:1em}
td{background:#213043;width:160px;padding:10px}img{image-rendering:pixelated;height:96px}img.native{height:auto}
th:first-child{text-align:left}</style><table><tr><th>Fighter</th><th>R50</th><th>R51</th><th>R51 original size</th></tr>"""
                                         +''.join(panels)+'</table>')
    return results


def bombs():
    from bomb import configure
    # Match the R38 bomb mesh used by the integrated roster.
    frozen=ROOT/'artifacts/throw-r44/workspace'
    mod=configure(frozen/'scripts/bomberman/runtime/check_playtest_feedback_v1.py')
    B,T=mod['B'],mod['Feedback']
    B.CONFIG=SimpleNamespace(rom=R,symbols=S,with_entry=False)
    T.setUpClass()
    test=T('test_feedback_both_damage_paths_detonate_only_once')
    rows=[]
    for sign in (-1,1):
        for fuse in (180,60,14,1,0):
            c=test.fixture(0xe5,facing=sign)
            obj,it,node=test.item(c,x=90*sign,timer=fuse)
            # The sizzle calls the audio service every 32 ticks.
            test.effects(c)
            c.write(0x80046700,obj)
            def release(mode):
                c.r[5]=mode
                c.run(test.label('release_','BombermanBomb'),a0=B.O)
            release(2)
            assert c.read(it+0x2c0)==fuse
            release(3)
            life=c.read(it+0x2c0)
            assert life==(max(fuse,60) if fuse else 0)
            if not fuse:continue
            assert c.float_at(it+0x2c)==52*sign
            dist=0
            for t in range(30):
                c.run(test.label('main_','BombermanBomb'),a0=obj)
                speed=sign*c.float_at(it+0x2c)
                dist+=speed
            assert abs(speed-52*.996**30)<.01
            release(3)
            assert c.read(it+0x2c0)==life-30
            rows.append(dict(facing=sign,before=fuse,launch=life,travel30=round(dist),speed30=speed,second=life-30))
    return rows


def polish():
    image=CssRom(R)
    L=symbols(S)
    return dict(css=spin(image,L),hud=artwork(image,L,compiled_file_table(image)),kick=bombs(),
                surfaces=ledges(image,L))


def jab():
    # Run real Dream Land actors through the two jab contacts and recovery.
    import check_throw_pair as native
    from tests.blitz_mips import signed
    path=ROOT/'scripts/contact_r49/scenes.py'
    src=path.read_text()
    body=src[src.index('def pair('):src.index('def scene(')]
    info=read(OUT/'build.json')
    env=dict(globals(),native=native,signed=signed,info=info)
    exec(compile(body,str(path),'exec'),env)
    q,run,players,ready,step=env['pair']('Gengar','Gengar',0,'jab')
    for o,p in players[::2]:
        run(0x8014ea44,o)
        assert q.read(p+0x24)==0xbe
    rows=[]
    for tick in range(1,45):
        row=step()
        rows.append(row)
        print(tick,[(x['action'],x['percent'],round(x['x'])) for x in row],flush=True)
        if tick>=18 and all(x['action']=='0xa' for x in row[::2]):break
    write(OUT/'scene-pair.json',rows)
    assert all(x['action']=='0xa' and not x['percent'] for x in rows[-1][::2])
    return dict(damage=[sorted(set(r[j]['percent'] for r in rows)) for j in (1,3)],ticks=len(rows))



def interruptions(image,L):
    from tests.blitz_mips import CompiledRom
    class Actor(CompiledRom):
        def offset(self,a):
            return image.offset(a) if 0x80400000<=a<0x80800000 else CompiledRom.offset(a)
    rom=Actor(R)
    base=L['Character.KAMEK_character_struct']
    kind=image.fighter_id(base)
    bind=image.word(base+0x34)
    model=0x80700000
    raw=(E/'Kamek/KamekCoats.asm').read_text()
    obj={k:int(x,16)+model for k,x in re.findall(r'constant (BROOM|SIGIL|EMPTY)\(0x([0-9a-f]+)\)',raw)}
    O,F,A,H=0x81000000,0x81001000,0x81002000,0x81003000
    cases=[]
    for air in (0,1):
        for cmd,act,prop in [('throw',228+air,'EMPTY'),('hex',230+air,'SIGIL'),('vault',235+air*3,'BROOM')]:
            vault=cmd=='vault'
            stem='KamekRecovery.' if vault else 'KamekSpecials.'+cmd+'_'
            for stop in (0x28,0x2f,0x54,0x55):
                for tick in ([3,7,21,39] if vault else [3,6]):
                    c=Mips(rom)
                    c.map(O,bytes(0x10000))
                    c.map(bind,struct.pack('>I',model))
                    for p,x in [(O+0x84,F),(F+4,O),(F+8,kind),(F+0x14c,air),(F+0x9c8,A),(A+0x64,2),
                                (F+0x930,H),(H+4,O),(H+0x50,obj['EMPTY'])]:
                        c.write(p,x)
                    def state(cpu):
                        assert cpu.r[5]==act
                        cpu.write(F+0x24,act)
                    def rise(cpu):
                        cpu.write(F+0x14c,1)
                        cpu.write(F+0x148,1,1)
                    c.traps[0x800e6f24]=state
                    c.traps[0x800deec8]=rise
                    c.run(L[stem+('air_' if air else 'ground_')],a0=O)
                    c.r[5]=act
                    c.run(L['KamekCoats.changed_'],a0=F)
                    assert c.read(H+0x50)==obj[prop]
                    for t in sorted({0,tick,min(7,tick)}):
                        c.float_at(O+0x78,t)
                        c.run(L[stem+'main_'],a0=O)
                    # Model SetStatus's incoming action write before the
                    # outgoing proc_status. Preserve its knockback/ledge pose.
                    c.write(F+0x24,stop)
                    c.float_at(F+0x48,-17)
                    c.float_at(F+0x4c,39)
                    c.run(c.read(F+0xa0c),a0=O)
                    c.r[5]=stop
                    c.run(L['KamekCoats.changed_'],a0=F)
                    c.float_at(O+0x78,46)
                    for fn in (['main_','physics_','map_'] if vault else ['main_']):
                        c.run(L[stem+fn],a0=O)
                    assert c.read(F+0x24)==stop and c.read(H+0x50)==obj['EMPTY']
                    assert not c.read(F+(0x188 if vault else 0x17c))
                    assert c.float_at(F+0x48)==-17 and c.float_at(F+0x4c)==39
                    cases.append([act,stop,tick])
    return cases


def size(image,L,table):
    from tests.blitz_mips import word_float
    root=L['Character.DRAGONITE_character_struct']
    data=bytes(table[image.word(root)].extract('data'))[image.word(root+0x60):]
    F,A,H=0x81000000,0x81001000,0x81002000
    rows=[]
    for port in range(4):
        for factor in (1,1.5,2):
            q=Mips(image)
            q.map(F,bytes(0x4000))
            q.map(A,data[:0x100])
            for table_name in ('Size.multiplier_table','Size.base_multiplier_table'):
                q.map(L[table_name],bytes(16))
            q.write(F+0x9c8,A)
            q.write(F+0x8e8,H)
            q.write(F+13,port,1)
            q.float_at(L['Size.multiplier_table']+4*port,factor)
            q.float_at(L['Size.base_multiplier_table']+4*port,q.float_at(A))
            q.r[17]=F
            q.r[25]=F+128
            q.run(L['Size.adjust_top_joint_and_ecb_'])
            q.r[2]=F
            q.f[6]=q.read(A+0x8c)
            q.run(L['Size.adjust_camera_center_point_._1'])
            actual=[word_float(q.f[6]),q.float_at(H+64)]+[q.float_at(F+x) for x in (0xb0,0xbc,0xc4,0xc8)]
            assert np.allclose(actual,np.array([690,1.5,1270,350,980,1320])*factor)
            rows.append([port,factor,*actual])
    ledges={}
    for action in range(0x54,0x64):
        idx=image.word(0x80128dd8+20*action)>>22
        if idx>=1022:continue
        file=image.word(image.word(root+0x64)+12*idx)
        assert 0<file<len(table)
        ledges[hex(action)]=len(table[file].extract('data'))
    assert ledges
    return dict(fields=rows,ledge_motion_bytes=ledges)


def moving():
    # Use the ROM's native Run poses and hurtboxes. Move the center
    # along the stage axis during the actual ground breath windows.
    folder=DEST/'Dragonite'
    record=read(folder/'contact.json')
    assert record['sha256']==digest(R)
    sys.path[:0]=[str(ROOT/'scripts/dragonite/stadium'),str(ROOT/'tests')]
    import roster
    body=inspect.getsource(roster.roster)
    for old,new in [('if i in (12,27,28):','if i not in (4,8,10):'),
                    ('0x80128DD8+10*20','0x80128DD8+16*20'),
                    ('for tick in (0,13,26):','for tick in range(26):'),
                    ("write(folder/'roster.json',out)","write(folder/'running.json',out)"),
                    ('assert len(out)==n-3','assert len(out)==3')]:
        assert body.count(old)==1
        body=body.replace(old,new)
    env=vars(roster).copy()
    exec(body,env)
    targets=env['roster'](folder)
    report={}
    for k in ('RAGE_GROUND','BEAM_GROUND'):
        volumes=record['routes'][k]['volumes']
        rows=[]
        for n,v in targets.items():
            for phase in (0,6,12):
                for sign in (-1,1):
                    for speed in (14,32,48):
                        for gap in (0,100,180):
                            start=288+v['jostle']+gap
                            contacts=[]
                            for j,(tick,attack) in enumerate(volumes.items()):
                                body=np.array(v['frames'][phase+j])
                                body[:,[0,2]]*=sign
                                body[:,2]+=max(288+v['jostle'],start+sign*speed*j)
                                delta=body[:,None,:3]-np.array(attack)[None,:,:3]
                                if (np.linalg.norm(delta,axis=2)<body[:,None,3]+np.array(attack)[None,:,3]).any():
                                    contacts.append(int(tick))
                            rows.append([n,phase,sign*speed,gap,contacts])
        report[k]=dict(cases=len(rows),misses=[row for row in rows if not row[-1]],contacts=rows)
    return report


def recovery():
    image=CssRom(R)
    L=symbols(S)
    return dict(kamek=interruptions(image,L),dragonite=size(image,L,compiled_file_table(image)),running=moving())



def motion():
    from scripts.humanoid.animation import decode_tracks,decode_track
    from scripts.contact_r49.pose import world
    from scripts.gengar_punch_proposals import metrics
    from moves import reactions,slices
    image=CssRom(R)
    files=compiled_file_table(image)
    L=symbols(S)
    def route(name,action):
        actor=L['Character.'+name+'_character_struct']
        param=image.word(0x80128dd8+action*20)>>22
        assert param<1022
        ref=image.word(actor+0x64)+12*param
        return image.word(ref),image.word(ref+4),image.word(ref+8)
    def blob(i):
        return bytes(files[i].extract('data'))
    jab_id,cmd,flags=route('GENGAR',190)
    assert cmd==L['Gengar.JabPair'] and flags==1
    g=metrics(blob(jab_id),18,1)
    for t,k in [(4,'5'),(10,'13')]:
        assert g['records'][t]['hands'][k]['tip_clearance_past_whole_body']>60
    menu=L['Character.BORIS_menu_array']
    start,pose=[decode_tracks(blob(image.word(menu+i)),26) for i in (0,48)]
    assert all(x.initial==start[i].initial for i,x in pose.items())
    yaws=[]
    for t in np.arange(0,52.01,.25):
        w=world(pose,t)
        angles=[math.degrees(math.atan2(w[j][0,2],w[j][2,2])) for j in (5,6,12)]
        assert max(map(abs,angles))<10 and max(angles)-min(angles)<1.1
        yaws.append(angles)
    assert max(map(abs,yaws[-1]))<.1
    mundo={}
    for act,(k,curve,edits) in zip([*range(0x25,0x2e),0x43,0x44,0x47,0x48,0x51,0x9c,0x9d,0x98,0x9a,0xab],reactions(),strict=True):
        rel=Path('DrMundo/animations')/f'NATIVE_{k:04X}.bin'
        idx,script,flags=route('DRMUNDO',act)
        raw=blob(idx)
        assert raw==(E/rel).read_bytes(),(act,rel,idx)
        prev=(DEST/'baseline'/rel).read_bytes()
        extra=int(bool(flags&0xc0000000))
        p0,p1=[slices(s,25+extra+int(bool(flags&0x20000000))) for s in (prev,raw)]
        for i,(a,b) in enumerate(zip(p0,p1)):
            if i-extra not in edits:
                assert a==b
                continue
            x=decode_track(prev[a:min(v for v in p0 if v>a)])
            y=decode_track(raw[b:min([v for v in p1 if v>b]+[len(raw)])])
            assert (x.duration,x.initial,x.final,x.loop)==(y.duration,y.initial,y.final,y.loop)
            assert all(x.sample(t)[3:]==y.sample(t)[3:] for t in range(x.duration+1))
        mundo[hex(act)]=dict(clip=rel.stem,duration=x.duration,rotations=list(edits))
    assert len(mundo)==19
    arms={}
    for slot,joint in [('LANDING_BAIR',15),('THROW_B',9)]:
        rel=Path('Stout/animations')/(slot+'.bin')
        tracks=[decode_tracks((d/rel).read_bytes(),26) for d in (DEST/'baseline',E)]
        rows=[]
        for t in range(tracks[0][0].duration+1):
            before,after=[world(tr,t) for tr in tracks]
            if slot=='THROW_B': assert np.allclose(before[16],after[16])
            rows.append([t,*[round(abs((np.linalg.inv(w[6])@w[joint])[0,3]),2) for w in (before,after)]])
        assert max(r[2]-r[1] for r in rows)>17
        arms[slot]=rows
    return dict(boris=yaws,mundo=mundo,stout=arms,gengar=g)



def ledges(image,L):
    """Run the compiled Up B map code through the native surface classifier."""
    from tests.blitz_mips import CompiledRom
    class Recovery(CompiledRom):
        def offset(self,a):
            return image.offset(a) if 0x80400000<=a<0x80800000 else CompiledRom.offset(a)
    rom=Recovery(R)
    rows=[]
    for name in ('Kamek','Dragonite'):
        kind=image.fighter_id(L['Character.'+name.upper()+'_character_struct'])
        stem=name+'Recovery.'
        for face in (-1,1):
            for edge in (False,True):
                c=Mips(rom)
                o,f,a=0x81000000,0x81001000,0x81004000
                c.map(o,bytes(0x10000))
                for address,val in [(o,0x3e8),(o+0x84,f),(f+4,o),(f+8,kind),(f+0x44,face),
                                    (f+0x14c,1),(f+0x9c8,a),(a+0x64,6 if name=='Dragonite' else 2)]:
                    c.write(address,val)
                events=[]
                def status(cpu):
                    action=cpu.r[5]
                    events.append(action)
                    cpu.write(f+0x24,action)
                    if action!=0xee:
                        cpu.run(cpu.read(f+0xa0c),a0=o)
                c.traps[0x800e6f24]=status
                c.run(L[stem+'air_'],a0=o)
                assert events==[0xee]
                c.write(f+0xd2,0x1000 if edge else 0,2)
                calls=[]
                def terrain(cpu):
                    calls.append(tuple(cpu.r[4:8]))
                    cpu.r[2]=1
                def cliff(cpu):
                    cpu.r[5]=0x54
                    cpu.run(0x800e6f24,a0=o)
                c.traps[0x800da034]=terrain
                c.traps[0x80144c24]=cliff
                c.traps[0x800dee98]=lambda cpu:cpu.write(f+0x14c,0)
                c.run(L[stem+'map_'],a0=o)
                assert calls==[(f+0x78,0x800de45c,o,1)],calls
                assert events==[0xee,0x54 if edge else 0x3b] and not c.read(f+0x188),events
                rows.append([name,face,'ledge' if edge else 'floor',events])
    return rows
