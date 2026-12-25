"""Read the delivered bytes back and run the native two-fighter release fixture."""
import sys,json,re,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human'),str(ROOT/'scripts'),str(ROOT/'tests')]
from check import sha,write,audit,CssRom,symbols,compiled_file_table,BASE
from scripts.base_human import throws
D=ROOT/'artifacts/zangief/cyclone'
# Adapted from scripts/base_human/throws.py for the high toss and the bridge.
def exercise(case,facing,back):
    """Hold exit through actual release, clear both links, then enter grab search again."""
    from scripts.base_human.throws import grab
    o,fp,v = grab.O,grab.FP,grab.VFP
    slot,action,flag,at,damage = ('THROW_B',170,2,18,13) if back else ('THROW_F',169,1,16,10)
    c = case.fixture(facing=facing)
    # Tilted throws use the resident trigonometric coefficients at release.
    # Same address mapping as the native pair fixture (ROM 0x1000 -> 80000400).
    c.map(0x8003e300,case.rom.data[0x3ef00:0x3f000])
    case.held(c)
    c.run(c.read(v+0x9E0),a0=grab.V)
    assert c.read(fp+0x24)==0xA8 and c.read(v+0x24)==0xAC
    assert c.read(fp+0x9D8)==0 and c.read(fp+0x9DC)==case.label('wait_interrupt_')
    c.write(fp+0xB18,32)
    c.write(fp+0x1C2,facing*(-80 if back else 80),1)
    c.write(fp+0x1C4,0,1)
    c.run(c.read(fp+0x9DC),a0=o)
    assert c.read(fp+0x24)==action and c.read(v+0x24)==0xBA
    assert c.read(fp+0x9D4)==case.label('throw_main_')
    assert c.read(fp+0x9D8)==c.read(fp+0x9DC)==0
    signals = []
    for tick in range(1,case.tracks[slot][0].duration+1):
        c.float_at(o+0x78,tick)
        c.run(0x800E02A8,a0=o)
        event = c.read(fp+0x184)
        if event:
            signals.append((tick,event))
            case.set_pose(c,slot,tick)
        c.run(c.read(fp+0x9D4),a0=o)
        if c.read(fp+0x24)!=action:
            break
    assert signals==[(at,flag)]
    assert c.percent==[(v,damage)] and len(c.damage)==1
    assert c.damage[0]['lr']==((facing if back else -facing)&0xffffffff)
    assert c.read(fp+0x840)==c.read(v+0x844)==c.read(fp+0x184)==0
    assert c.read(fp+0x24) in (0xA,0xE)
    c.write(fp+0x1C2,0,1)
    case.begin_search(c)
    assert c.read(fp+0x24)==0xA6 and len(c.damage)==1
    return dict(fighter=case.name,action=slot,release=at,damage=damage,facing=facing,next_search=7)

def check(v,paired=True):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    dest=D/v
    info=json.loads((dest/'build.json').read_bytes())
    path=dest/info['rom'];sym=dest/'logfile.log'
    assert sha(path)==info['sha256']
    write(dest/'boot.json',audit(path,sym))
    rom=CssRom(path);labels=symbols(sym);table=compiled_file_table(rom)
    files={k:int(n,16) for k,n in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(dest/'File.asm').read_text())}
    base=labels['Character.ZANGIEF_character_struct']
    assert rom.fighter_id(base)==int(info['id'],16)
    print('Identity and boot image OK',info['id'])
    for k,clip in json.loads((dest/'Zangief/animation_sources.json').read_bytes()).items():
        b=(dest/'Zangief/animations'/(k+'.bin')).read_bytes()
        raw=bytes(table[files['ZANGIEF_ANIM_'+k]].extract('data'))
        assert raw[:len(b)]==b and len(raw)-len(b)<16,k
    common={k:int(n,16) for k,n in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(D/'workspace/src/Action.asm').read_text())}
    routes=[]
    pat=r'Character.edit_(menu_)?action_parameters\(ZANGIEF,\s*([\w.]+),\s*File\.ZANGIEF_ANIM_(\w+),\s*([^,]+),\s*(0x\w+)\)'
    for asm in (dest/'Zangief').glob('*.asm'):
        for menu,token,slot,command,flag in re.findall(pat,asm.read_text()):
            action=common[token[7:]] if token.startswith('Action.') else int(token,0)
            if menu:row=rom.word(base+0x68)+12*action
            else:
                rec=0x80128DD8+action*20 if action<0xdc else labels['Character.ZANGIEF_action_array']+20*(action-0xdc)
                row=rom.word(base+0x64)+12*(rom.word(rec)>>22)
            assert rom.word(row)==files['ZANGIEF_ANIM_'+slot],(token,slot,hex(rom.word(row)))
            assert rom.word(row+8)==int(flag,16),(slot,flag)
            if command!='-1':
                candidates=[v for k,v in labels.items() if k==command or k.endswith('.'+command)]
                assert rom.word(row+4) in candidates,(token,command)
            routes.append((token,slot,command,flag))
    pending=set(k.name[:-4] for k in (dest/'Zangief/animations').glob('*.bin'))-{x[1] for x in routes}
    if int(v[1:3])>=7:assert pending=={'SPD_RECOVERY','SPD_HOLD'},pending
    # Added actions follow the Falcon rows and must retain the helper-29 bit.
    table_addr=labels['Character.ZANGIEF_action_array']
    hold=next(i for i in range(64) if rom.word(table_addr+i*20+4)==labels['ZangiefSPD.hold_main_'])
    for offset,k,command,bits in [(0,'SPD_HOLD','hold_moveset',0x10000001),(1,'SPD_RECOVERY','empty_moveset',1)]:
        idx=rom.word(table_addr+(hold+offset)*20)>>22
        row=rom.word(base+0x64)+12*idx
        assert rom.word(row)==files['ZANGIEF_ANIM_'+k] and rom.word(row+8)==bits
        assert rom.word(row+4)==labels['ZangiefMovesData.'+command]
        routes.append((hex(0xdc+hold+offset),k,command,hex(bits)))
    print('Routes checked including capture and recovery',len(routes))
    write(dest/'routes.json',routes)
    print('Native animation resources match',info['clips'])
    if '--full' in sys.argv:
        from check import heap,patch,SimpleNamespace,Capture,probe
        subject=dict(labels,**{'Character.SCORPION_character_struct':base})
        with patch.object(heap,'symbols',return_value=subject),patch.object(heap,'SSBtbl',SimpleNamespace(fromROM=lambda _:table)):
            mem=heap.verify(path,sym)
        assert int(mem['fighter_id'],16)==int(info['id'],16)
        mem['schema']='zangief-motion-heap-v1'
        write(dest/'heap.json',mem)
        print('Motion heap',mem['complete_motion_heap_bytes'])
        hold=probe(Capture(path,rom.source),labels,rom.fighter_id(base))
        assert not hold['recursive'] and hold['exit']=='0x0'
        assert int(hold['input'],16)==labels['Zangief.ZangiefGrabs.wait_interrupt_']
        for case,req in hold['cases'].items():assert len(req)==1 and int(req[0][0],16)==(170 if case.endswith('back') else 169)
        write(dest/'hold.json',hold)
        print('Grab wait exits',len(hold['cases']))
        data=[]
        for name in ('ShieldOn','Shield','ShieldOff','RollF','RollB','DamageFlyMid','DamageFlyRoll','DownStandD','TechF',
                     'CliffCatch','CliffWait','CliffClimbQuick1','CliffClimbQuick2','BatSmash','HammerWalk','RayGunShoot','Rebirth','Kneebend'):
            if name not in common:continue
            action=common[name]
            rec=0x80128DD8+20*action
            param=rom.word(base+0x64)+12*(rom.word(rec)>>22)
            file=rom.word(param)
            entry=dict(action=name,file=hex(file),flags=hex(rom.word(param+8)))
            if 0<file<0x10000:
                raw=bytes(table[file].extract('data'))
                entry['bytes']=len(raw);entry['header']=raw[:8].hex()
            data.append(entry)
        write(dest/'inherited.json',data)
    if int(v[1:3])>=2:
        people={'Zangief':{'scale':1.08}}
        profile=json.loads((BASE/'profile.json').read_bytes())
        from unittest.mock import patch
        with patch.object(throws,'exercise',exercise):
            results=throws.test_release(path,labels,table,people,profile)
        write(dest/'releases.json',results);print(results)
        if paired:
            original=throws.attach
            if int(v[1:3])>=9:
                # Both throws now turn the receiving fighter. Verify the full
                # native rotation and point in place of the old upright test.
                from scripts.zangief.cyclone.pair import verify
                original=verify
            sizes=dict(small={'scale':.7},mirror={'scale':1.08},large={'scale':1.41})
            with patch.object(throws,'attach',lambda case,_:original(case,sizes)):
                cases=throws.test_release(path,labels,table,people,profile,paired=True)
            write(dest/'attachments.json',cases);print(len(cases),'attachment sequences')
if __name__=='__main__':check(sys.argv[1],'--quick' not in sys.argv)
