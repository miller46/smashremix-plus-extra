"""Exercise the installed callbacks against bounded engine calls, independent of Blender."""
import json
import struct
from source import write, ROOT, SCALE
from tests.blitz_mips import Mips
from tests.css_native_files import NativePreviewFiles


def callback(rom,labels,fighter,k,status,facing,duration):
    obj,fp,attrs=0x81100000,0x81101000,0x81103000
    c=Mips(rom)
    c.map(obj,bytes(0x4000))
    c.write(obj+0x84,fp)
    c.write(fp+8,fighter)
    c.write(fp+0x44,facing)
    c.write(fp+0x9c8,attrs)
    c.write(attrs+0x64,2)
    c.write(fp+0x14c,int(k.endswith('AIR')))
    leap=k.startswith('USP')
    scope='HulkSky.' if leap else 'HulkSpecial.'
    start=scope+{'NSP':'clap_','USP':'','DSP':'smash_'}[k[:3]]+k[4:].lower()+'_'
    action=labels['Character.HULK_action_array']+(status-0xdc)*20
    main,interrupt,physics,collision=struct.unpack('>4I',rom.block(action+4,16))
    assert [main,interrupt,physics,collision]==[labels[scope+'main_'],0,
                        labels['HulkSpecial.physics_'],labels[scope+'collision_']]
    c.traps[0x800E6F24]=lambda m:m.write(fp+0x24,m.r[5])
    c.traps[0x800DEEC8]=lambda m:m.write(fp+0x14c,1)
    c.traps[0x800DEE98]=lambda m:m.write(fp+0x14c,0)
    exits=[]
    c.traps[0x800DEE54]=lambda m:exits.append('wait/fall')
    c.traps[0x801438F0]=lambda m:exits.append('special fall')
    c.run(labels[start],a0=obj)
    assert c.read(fp+0x24)==status
    cleanup=c.read(fp+0xa0c)
    trace=[]
    for t in [0,1,4,5,6,10,11,11,16,20,duration-1,duration]:
        c.float_at(obj+0x78,t)
        c.run(main,a0=obj)
        trace.append([t,c.float_at(fp+0x48),c.float_at(fp+0x4c)])
        if t<duration:assert not exits
    assert exits==['special fall' if leap else 'wait/fall']
    if leap:
        assert trace[3]==[5,33*facing,105]
        assert sum(address==0x800DEEC8 for address,_ in c.calls)==1
    if k=='DSP_AIR':
        assert trace[6][2]==-80 and sum(addr==fp+0x4c for addr,_ in c.writes)==1
    c.run(cleanup,a0=obj)
    assert all(c.read(fp+i)==0 for i in (0x17c,0x180,0x184))
    c.run(labels[start],a0=obj)
    c.float_at(obj+0x78,7)
    c.run(main,a0=obj)
    c.run(cleanup,a0=obj)
    assert all(c.read(fp+i)==0 for i in (0x17c,0x180,0x184))
    c.run(labels[scope+'depart_'],a0=obj)
    assert c.read(fp+0x14c)==1
    c.run(labels[scope+'land_'],a0=obj)
    assert c.read(fp+0x14c)==0 and c.read(fp+0x24)==0x3b
    return dict(action=k,side=facing,exit=exits[0],interruption=7,landing='0x3b',velocities=trace)


def windows(rom,address,cues=None):
    active=[]
    result=[]
    tick=0
    for _ in range(90):
        value=rom.word(address)
        if not value:
            assert not active
            return result
        op=value>>26
        if op==1:
            tick+=value&65535
        elif op==6:
            if active:
                result.append(dict(first=first,stop=tick,boxes=active))
            active=[]
        elif op==3:
            if not active:
                first=tick
            assert first==tick
            r,x,y,z=struct.unpack('>Hhhh',rom.block(address+4,8))
            active.append(dict(bone=(value>>13)&127,center=[x,y,z],radius=r/2,
                               damage=(value>>5)&255,mask=rom.word(address+12)&3))
            address+=16
        elif op==38:
            address+=12
        else:
            assert op in (14,17,18,22),hex(value)
            if cues is not None:
                cues.append((tick,op,value&0xffff))
        address+=4
    raise ValueError('Unterminated attack')


def spacing(stage,result,width):
    """Compare packed poses with idle hurt volumes sampled in the roster audit."""
    import base64
    import numpy as np
    targets=ROOT/'artifacts/recovery-r53/Dragonite/roster.json'
    if not targets.exists():
        print('Missing reference hurt volumes, skipping spacing study')
        return
    roster=json.loads(targets.read_bytes())
    actor=json.loads((stage/'actor.json').read_bytes())
    rows={}
    for k,windows in result.items():
        motion=np.frombuffer(base64.b64decode(actor['clips'][k]['world']),'<f4').reshape(-1,25,3,4)
        for i,window in enumerate(windows):
            centers=[]
            for t in range(window['first'],window['stop']):
                for box in window['boxes']:
                    j=box['bone']
                    p=box['center']
                    v=motion[t,j-4]@[*p,1] if j else np.array(p)
                    centers.append([*(v*SCALE),box['radius']])
            points=np.array(centers)
            sides=[1,-1] if k=='DSP_GROUND' else [-1] if i or k=='BAIR' else [1]
            for side in sides:
                key=k+('_rear' if side<0 else '')
                rows[key]={}
                for name in ('KIRBY','PUFF','MARIO','DONKEY'):
                    b=np.array(roster[name]['frames'])
                    d=width+roster[name]['jostle']
                    diff=points[None,None,:,:3]*[side,1,side]+b[:,:,None,:3]*[1,-1,1]
                    def gap(offset):
                        values=np.linalg.norm(diff-offset,axis=-1)-b[:,:,None,3]-points[:,3]
                        return round(float(values.min(axis=(1,2)).max()),1)
                    if k.endswith('AIR') or k.startswith('USP'):
                        lo,hi=([0,-160,d],[0,320,d+160])
                        if k=='UAIR':lo,hi=[0,160,0],[0,800,d]
                        if k in ('DAIR','DSP_AIR'):lo,hi=[0,-500,0],[0,0,d]
                        rows[key][name]=dict(best_air=gap(np.clip(diff,lo,hi)))
                    else:
                        rows[key][name]=dict(close=gap([0,0,d]),step=gap([0,0,d+80]))
    write(stage/'candidate/spacing.json',dict(jostle=width,rows=rows))


def check(stage,rom,labels,fighter,clips,matches,width):
    dest=stage/'candidate'
    if 'USP_AIR' not in clips:
        return
    data=[]
    for k,status in [('NSP_GROUND',0xe4),('NSP_AIR',0xe5),('DSP_GROUND',0xe6),
                     ('DSP_AIR',0xe7),('USP_GROUND',0xeb),('USP_AIR',0xee)]:
        for s in (1,-1):
            data.append(callback(rom,labels,fighter,k,status,s,clips[k]['duration_ticks']))
    write(dest/'specials.json',data)
    result={}
    for token,k,pointer in matches:
        m=clips[k]['markers']
        if 'HIT_ON' not in m or token in ('0xDC','0xDD','0xDE','0xDF'):
            continue
        cues=[]
        rows=windows(rom,rom.word(int(pointer,16)+4),cues)
        if k.startswith('NSP') and 'CONTACT' in m:
            import re
            asm=(stage.parent/'workspace/build/extra_characters/Hulk/main.asm').read_text()
            def sound(name):
                return int(re.search(r'constant '+name+r'\((0x[0-9A-Fa-f]+)\)',asm)[1],16)
            assert cues==[(m['CALL'],22,1),(m['CALL'],18,sound('EFFORT')),
                          (m['CONTACT'],14,sound('CLAP')),(m['CLOSE'],22,0)],cues
            write(dest/(k+'.json'),dict(events=cues,markers=m))
        expected=[(m['HIT_ON'],m['HIT_OFF'])]
        if 'HIT_2_ON' in m:
            expected.append((m['HIT_2_ON'],m['HIT_2_OFF']))
        assert [(r['first'],r['stop']) for r in rows]==expected,(k,rows)
        result[k]=rows
    write(dest/'contacts.json',result)
    if (stage/'package/suits.asm').exists():
        _,_,pointer=next(row for row in matches if row[1]=='GRAB')
        command=rom.word(int(pointer,16)+4)
        expected=clips['GRAB']['markers']
        assert rom.word(command)>>26==6
        for offset in range(4,40,4):
            header=rom.word(command+offset)
            if header>>26==3:
                radius,x,y,z=struct.unpack('>Hhhh',rom.block(command+offset+4,8))
                assert rom.word(command+offset-4)&65535==expected['SEARCH_ON']
                assert (rom.word(command+offset+20)&65535)+expected['SEARCH_ON']==expected['SEARCH_OFF']
                assert rom.word(command+offset+24)>>26==6
                box=dict(bone=(header>>13)&127,center=[x,y,z],radius=radius/2)
                result['GRAB']=[dict(first=expected['SEARCH_ON'],stop=expected['SEARCH_OFF'],boxes=[box])]
                write(dest/'grab.json',result['GRAB'])
                break
        assert 'GRAB' in result
    spacing(stage,result,width)
    print(len(data),'special paths,',len(result)-int('GRAB' in result),'compiled strike clocks')
    info=json.loads((stage/'model.json').read_bytes())
    if 'costumes' not in info:
        return
    profile=json.loads((stage/'package/profile.json').read_bytes())
    files=NativePreviewFiles(rom,labels)
    files.initialize()
    assert files.load(fighter,0)
    cpu=files.cpu
    base=cpu.read(0x80116E10+fighter*4)
    attrs=files.main(fighter)+cpu.read(base+0x60)
    body=cpu.read(cpu.read(base+0x34))
    assert cpu.read(attrs+info['attribute'])==body+info['header']
    variants=[v['displays'] for v in info['costumes'].values()]
    offsets={j:0x8e8+4*profile['joints'][int(j)]['engine_id'] for j in variants[0]}
    actors=[0x80340000,0x80344000]
    expected={}
    for fp in actors:
        cpu.write(fp+8,fighter)
        cpu.write(fp+0x9c8,attrs)
        for n,offset in enumerate(offsets.values()):
            cpu.write(fp+offset,fp+0x1200+0x120*n)
    tests=[]
    for port,slot in [(0,0),(1,1),(0,3),(1,2),(0,99),(1,3),(0,2),(1,0)]:
        fp=actors[port]
        cpu.write(fp+16,slot,1)
        cpu.run(labels['HulkUniforms.update_'],a0=fp)
        expected[fp]=variants[slot if slot<4 else 0]
        for actor,displays in expected.items():
            for j,offset in offsets.items():
                ptr=cpu.read(cpu.read(actor+offset)+0x50)
                assert ptr==body+displays[j],(port,slot,j,hex(ptr))
        tests.append([port,slot])
    write(dest/'costumes.json',tests)
    print(len(tests),'costume changes on two actors')
    if 'clap' in info:
        check_clap(stage,info,labels,cpu,actors,profile,body,clips)


def check_clap(stage,info,labels,cpu,actors,profile,body,clips):
    """Evaluate the relocated display list switch and the packed hand trajectories."""
    import base64
    import numpy as np
    rows=info['clap']
    changes=[]
    offsets={j:0x8e8+4*profile['joints'][int(j)]['engine_id'] for j in rows[0]}
    for fp in actors:
        for i,(j,offset) in enumerate(offsets.items()):
            node=fp+0x2000+0x120*i
            cpu.write(fp+offset,node)
            cpu.write(node+0x50,body+rows[0][j])
    active=[0,0]
    for port,action,direction,flag,target in [
            (0,0xe4,1,0,0),(0,0xe4,1,1,1),(1,0xe5,-1,1,2),
            (0,0x48,1,1,0),(1,0xe5,-1,0,0),(1,0xe4,-1,1,2),
            (0,0xe5,1,1,1),(1,0x3b,-1,1,0),(0,0xa,1,0,0),(1,0xe7,-1,1,0)]:
        fp=actors[port]
        cpu.write(fp+0x24,action)
        cpu.write(fp+0x44,direction)
        cpu.write(fp+0x180,flag)
        cpu.run(labels['HulkUniforms.update_'],a0=fp)
        active[port]=target
        for owner,row in zip(actors,active):
            for j,offset in offsets.items():
                dl=cpu.read(cpu.read(owner+offset)+0x50)
                assert dl==body+rows[row][j],(action,port,row,j,hex(dl))
        changes.append([port,hex(action),direction,flag,list(active)])
    actor=json.loads((stage/'actor.json').read_bytes())
    def unpack(data,shape):
        return np.frombuffer(base64.b64decode(data),'<f4').reshape(shape)
    v=unpack(actor['palms'][0]['verts'],(-1,4))
    gaps={}
    for k in ('NSP_GROUND','NSP_AIR'):
        m=clips[k]['markers']
        motion=unpack(actor['clips'][k]['world'],(-1,25,3,4))
        assert actor['window']==[m['CALL'],m['CLOSE']]
        values=[]
        for t in range(m['CALL'],m['CLOSE']):
            a,b=[(motion[t,j,:,:3]@v[v[:,0]==j,1:].T+motion[t,j,:,3:]).T for j in (6,12)]
            gap=float(np.linalg.norm(a[:,None]-b,axis=2).min())
            values.append([t,round(gap,2)])
            if m['HIT_ON']<=t<m['HIT_OFF']:
                assert gap<2 and a[:,0].min()>-3 and b[:,0].max()<3
            else:
                assert gap>15,(k,t,gap)
        gaps[k]=values
    write(stage/'candidate/thunderclap.json',dict(switches=changes,nearest_vertices=gaps))
    print('Two-way callout, interruption and palm contact checked')
