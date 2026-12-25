"""Execute the same edge cases on the released R45 and its patched successor."""
from pathlib import Path
import os
import sys
import struct

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT/'scripts')]
from build_bomberman_motion29 import read, write, digest
from tests.blitz_mips import CompiledRom, Mips, MipsMemoryFault, STACK, symbols
from tests.test_css_preview_runtime import CssRom

BASE = ROOT/'artifacts/roster-r45/candidate'
DEST = ROOT/'artifacts/stability-r46'
ACTOR, FP, JOINT, OBJECT, DATA = (0x81000000 + i*0x1000 for i in range(5))
MAIN, END = 0x800465E8, 0x80800000
LIMIT, COUNT, FREE = 0x80046A12, 0x80046A0C, 0x800467FC
PICKUPS = ('CloakingDevice.pickup_cloaking_device_', 'Lightning.pickup_lightning_',
           'Pwing.pickup_pwing', 'FranklinBadge.pickup_franklin_badge',
           'SuperMushroom.collide_mushroom_', 'Stopwatch.pickup_stopwatch')


class Battle(CssRom):
    def offset(self, a):
        if 0x8013D930 <= a < 0x80190000:
            return CompiledRom.offset(a)
        return super().offset(a)


def fixture():
    q = Mips(image)
    q.map(0x80000400, image.data[0x1000:0x81000])
    q.map(0x80400000, image.block(0x80400000, L['custom_heap'] - 0x80400000))
    q.map(0x8018CFF0, bytes(16))
    q.map(0x80131460, struct.pack('>I', DATA))
    q.map(ACTOR, bytes(0x6000))
    q.map(0x800A50E8, struct.pack('>I', DATA+0x200))
    q.write(ACTOR+0x84, FP)
    q.write(FP+4, ACTOR)
    q.write(FP+8, 0x58)
    q.write(FP+0x24, 10)
    q.write(FP+0x78, JOINT)
    q.write(FP+0x8e8, JOINT)
    q.write(FP+0x44, 1)
    q.float_at(JOINT+0x40, 1)
    q.write(OBJECT+0x74, JOINT+0x200)
    q.write(OBJECT+0x84, DATA)
    q.write(0x800466FC, ACTOR)
    q.write(COUNT, 20)
    q.write(LIMIT, 20, 2)
    q.write(FREE, 0)
    q.write(LIMIT-2, 0x90, 2)
    q.write(MAIN+8, 0x803903E0)
    q.write(MAIN+12, 0x80380000)
    q.traps[L['FGM.play_']] = lambda cpu: None
    q.traps[0x800269C0] = lambda cpu: None
    return q


def snake(mode):
    q = fixture()
    q.write(FP+0x1C, 29 if mode=='early' else 30)
    q.r[16] = 0x12345678
    if mode=='capped':
        q.write(0x8018cff0, DATA)
    if mode=='success':
        q.traps[0x801655C8] = lambda cpu: cpu.r.__setitem__(2, OBJECT)
        q.traps[0x80167FA0] = q.traps[0x80168428] = lambda cpu: None
    # For an empty weapon pool or capped object list, execute the entire
    # native constructor, including the return of the unused weapon slot.
    q.traps[0x800D94C4] = lambda cpu: None
    q.run(L['SnakeSpecial.USmash.main'], a0=ACTOR)
    assert q.calls[-1][:1] == (0x800D94C4,) and q.calls[-1][1][0]==ACTOR
    assert q.r[29]==STACK
    assert q.read(DATA+0x268)==(256 if mode=='success' else 0)
    assert q.read(0x8018cff0)==(DATA if mode=='capped' else 0)
    if mode=='success':
        assert q.float_at(JOINT+0x240)==0.75
        assert [pc for pc,args in q.calls][-3:]==[0x80167FA0,0x80168428,0x800D94C4]
    if fixed:
        assert q.r[16]==0x12345678
    return mode


def pickup(name, allow=False):
    q=fixture()
    if allow:
        q.traps[0x80009968]=lambda cpu: cpu.r.__setitem__(2,OBJECT)
    q.write(L['Toggles.entry_flash_guard']+4,1)
    q.write(L['Toggles.entry_stopwatch_behaviour']+4,0)
    q.traps[L['Global.get_random_int_safe_']]=lambda cpu: cpu.r.__setitem__(2,50)
    q.r[6]=ACTOR
    q.r[16]=FP
    q.write(STACK+0x4C, ACTOR)
    q.write(FP+0xa28,0x11223344)
    gfx=L['GFXRoutine.port_override.override_table']
    q.write(gfx,0x12345678)
    q.run(L['Item.'+name], a0=FP, stop_at=0x800E3A5C if name.startswith('Super') else 0x80145C4C)
    assert q.r[29]==STACK
    if allow:
        assert q.read(OBJECT+0x40)==FP
    else:
        assert q.read(FP+0xa28)==0x11223344 and q.read(gfx)==0x12345678
        assert not q.read(FP+0x850)
        for key in ('FranklinBadge.players_with_franklin_badge','Pwing.players_with_pwing','Stopwatch.watch_routine_'):
            assert not q.read(L['Item.'+key])
        assert not q.read(DATA+0x108)
    return 'registered' if allow else 'skipped'


def watch_end(background=False):
    q=fixture()
    label='Item.Stopwatch.'
    watch=L[label+'watch_routine_']
    table=L[label+'clocked_out_players_']
    bg=L[label+'backfire_bg_object']
    q.write(watch,OBJECT)
    q.write(bg, DATA if background else 0)
    q.write(OBJECT+0x48,watch)
    q.write(OBJECT+0x40,FP)
    for off in range(0,32,4):
        q.write(table+off,0x76543210)
    # Enter the cleanup edge with a0 clobbered by the outgoing sound service.
    q.r[29]=STACK-0x24
    q.write(STACK-4,OBJECT)
    q.write(STACK-0x10,0x8FFFFFFC)
    drops=[]
    q.traps[0x80009A84]=lambda cpu:drops.append(cpu.r[4])
    q.run(L[label+'handle_active_stopwatch_._destroy_watch'],a0=0x606)
    assert q.r[29]==STACK and drops==([OBJECT, DATA] if background else [OBJECT])
    assert all(q.read(table+off)==0 for off in range(0,32,4))
    assert not q.read(bg) and not q.read(watch)
    return drops


def watch_cycle(mode):
    """Reserve a timer, attempt the optional flash, then leave the scene."""
    q=fixture()
    key='Item.Stopwatch.'
    timer=L[key+'engine_speed_timer']
    watch=L[key+'watch_routine_']
    bg=L[key+'backfire_bg_object']
    q.write(L['Toggles.entry_stopwatch_behaviour']+4,0)
    q.traps[L['Global.get_random_int_safe_']]=lambda cpu:cpu.r.__setitem__(2,50 if mode=='empty' else 0)
    q.traps[0x80009968]=lambda cpu:cpu.r.__setitem__(2,OBJECT)
    q.traps[L['Render.draw_rectangle_']]=lambda cpu:cpu.r.__setitem__(2,DATA)
    q.write(0x800466FC,0)
    if mode=='free':
        q.write(FREE,DATA)
    if mode in ('grow','free'):
        q.write(LIMIT,21,2)
    q.r[6]=ACTOR
    q.run(L[key+'pickup_stopwatch'],a0=FP,stop_at=0x80145C4C)
    drew=mode in ('grow','free')
    assert q.r[29]==STACK and q.read(watch)==OBJECT
    assert (L['Render.draw_rectangle_'] in [pc for pc,_ in q.calls])==drew
    assert q.read(bg)==(DATA if drew else 0) and bool(q.read(timer))==drew
    drops=[]
    q.traps[0x80009A84]=lambda cpu:drops.append(cpu.r[4])
    if drew:
        q.write(timer,1)
    for _ in range(2):
        if q.read(watch):
            q.run(L[key+'handle_active_stopwatch_'],a0=OBJECT)
    assert q.r[29]==STACK and not any(q.read(p) for p in (watch,timer,bg))
    assert drops==([OBJECT,DATA] if drew else [OBJECT])
    return 'expired' if drew else 'skipped'


def memory(current,other,expansion=False,first=False):
    q=fixture()
    bank=L['CharacterSelect.expansion_expansion_ram']
    top=0x803903e0
    for i,val in enumerate([top-other,top,END-current] if expansion else [top-current,top,END-other]):
        q.write(bank+4*i,0 if first else val)
    q.write(MAIN+8,END if expansion else top)
    q.write(MAIN+12,q.read(MAIN+8)-current)
    if first:
        q.write(L['custom_heap_address'],END-other)
    return q


def capacity(*args):
    q=memory(*args)
    q.r[14],q.r[15]=q.read(MAIN+8),q.read(MAIN+12)
    q.run(L['Stages.adjust_heap_check_'])
    return q.r[24]


def growth():
    q=memory(64,64)
    q.write(LIMIT,0xffff,2)
    before=[q.read(a) for a in (MAIN+8,MAIN+12,FREE,COUNT)]
    q.run(0x800078FC,limit=1500)
    assert q.r[2]==0 and q.r[29]==STACK
    assert before==[q.read(a) for a in (MAIN+8,MAIN+12,FREE,COUNT)]
    return 'refused'


def projectiles():
    """Exercise other fighters through the real weapon and object constructors."""
    hooks={'DragoniteSpecials':0x58,'DrMundoSpecials':0x57,'KamekSpecials':0x5a,
           'SubZeroIce':0x6b,'BlitzFootball':0x4e,'SkellingtonHead':0x68,
           'RodmanBasketball':0x65}
    rows=[]
    for hook,kind in hooks.items():
        for mode in ('empty','capped','fragmented'):
            q=memory(64,64)
            q.write(FP+8,kind)
            q.traps[0x800EDF24]=lambda cpu: None  # joint transform
            if mode!='empty':
                q.write(0x8018cff0,DATA)
            if mode=='fragmented':
                q.write(LIMIT,0xffff,2)
            q.r[17]=0x11111111
            q.run(L[hook+'.fire_'],a0=ACTOR,limit=1500)
            assert 0x8018cff0 in q.reads,hook
            if mode=='fragmented':
                assert MAIN+12 in q.reads and FREE in q.reads
                assert q.read(MAIN+12)==0x803903e0-64
            assert q.read(0x8018cff0)==(0 if mode=='empty' else DATA)
            assert q.read(COUNT)==20 and not q.read(FREE)
            assert q.r[29]==STACK and q.r[17]==0x11111111
            rows.append([hook,mode])
    return rows


def recycle():
    """Hold one available object across repeated attacks and KO cleanups."""
    q=memory(64,64)
    # Empty object lists and scheduler state. One normal free-list entry.
    q.map(0x80046600,bytes(0x600))
    q.write(LIMIT-2,0x90,2)
    q.write(LIMIT,0xffff,2)
    q.write(FREE,OBJECT)
    q.write(0x8018cff0,DATA)
    q.write(FP+0x1c,30)
    q.write(FP+0x9c8,JOINT)
    q.traps[0x800D94C4]=q.traps[0x800E98D4]=q.traps[0x80100BF0]=lambda cpu:None
    cursor=q.read(MAIN+12)
    for i in range(64):
        name,key=('FranklinBadge','franklin_badge') if i%2 else ('Pwing','pwing')
        label='Item.'+name+'.'
        port=(i//2)%4
        slot=L[label+'players_with_'+key]+port*4
        override=L['GFXRoutine.port_override.override_table']+port*4
        q.write(FP+13,port,1)
        q.write(FP+0x24,10)
        q.r[6]=ACTOR
        q.run(L[label+'pickup_'+key],a0=FP,stop_at=0x80145c4c)
        assert q.read(slot)==OBJECT and not q.read(FREE) and q.read(COUNT)==1
        assert q.read(override)
        q.run(L['SnakeSpecial.USmash.main'],a0=ACTOR,limit=1500)
        assert q.read(0x8018cff0)==DATA and q.read(COUNT)==1
        assert q.calls[-1][0]==0x800D94C4
        q.write(FP+0x24,0)
        q.run(L[label+'handle_active_'+key+'_'],a0=OBJECT)
        assert not q.read(slot) and not q.read(override)
        assert q.read(FREE)==OBJECT and q.read(COUNT)==0
        assert q.r[29]==STACK and q.read(MAIN+12)==cursor
    return dict(cycles=64,ports=4,objects=1)


def run(path):
    global image,L,fixed
    fixed=path!=BASE
    image=Battle(path/'ssb64asm_extra.z64')
    L=symbols(path/'symbols.log')
    receipt=read(path/'build.json')
    assert digest(path/'ssb64asm_extra.z64')==receipt['rom_sha256']
    assert digest(path/'symbols.log')==receipt['symbols_sha256']
    cases={mode:(lambda m=mode:snake(m)) for mode in ('empty','capped','success','early')}
    cases.update({name:(lambda n=name:pickup(n)) for name in PICKUPS})
    cases.update(watch=watch_end,growth=growth)
    results={}
    for name,test in cases.items():
        try:
            results[name]=test()
        except (AssertionError,MipsMemoryFault) as exc:
            if fixed:raise
            results[name]=str(exc)
        print(name,results[name],flush=True)
    sizes=[capacity(*args) for args in ((8,512,False,True),(64,512),(64,512,True),(512,64,True))]
    print('capacity',sizes)
    if fixed:
        assert sizes==[512]*4
        results['normal_pickups']={name:pickup(name,True) for name in PICKUPS}
        results['cleanup_with_background']=watch_end(True)
        results['stopwatch']={mode:watch_cycle(mode) for mode in ('capped','free','grow','empty')}
        results['projectiles']=projectiles()
        results['recycle']=recycle()
        memory_checks()
    else:
        for mode in ('empty','capped'):
            assert 'address 0x00000074' in results[mode]
        for name in PICKUPS:
            assert 'Write outside fixture memory at 0x40' in results[name]
        assert '0x64e' in results['watch']
        assert 'exceeded 1500 instructions' in results['growth']
        assert sizes==[67108872,64,576,576]
    write(DEST/('after.json' if fixed else 'before.json'),
          dict(sha256=receipt['rom_sha256'],cases=results,capacity=sizes))



def memory_checks():
    samples=[]
    for current,other,expanded in [(64,64,False),(512,64,False),(64,512,False),
                                   (64,512,True),(512,512,True),(144,1,False),
                                   (143,143,False),(145,1,True),(0,0,False)]:
        q=memory(current,other,expanded)
        q.map(0x8038f000,bytes(0x2000))
        q.map(END-0x1000,bytes(0x1000))
        q.write(LIMIT,0xffff,2)
        q.run(0x800078FC,limit=1500)
        top=0x803903e0
        lo,hi=(END,top) if expanded else (top,END)
        first=(lo-current+7)&~7
        second=(hi-other+7)&~7
        expected=first if first+144<=lo else second if second+144<=hi else 0
        assert q.r[2]==expected and q.read(COUNT)==20+int(bool(expected)),(q.r[2],expected)
        assert q.r[29]==STACK
        samples.append([current,other,expanded,expected])
    # Recycling an object is still possible when both regions are full.
    q=memory(0,0)
    q.write(LIMIT,0xffff,2)
    q.write(FREE,OBJECT)
    q.run(0x800078FC,limit=1500)
    assert q.r[2]==OBJECT and q.read(COUNT)==21
    # A bounded fighter file buffer cannot borrow space from a different arena.
    for available in [0,140,144,256]:
        q=memory(1024,1024)
        q.write(LIMIT,0xffff,2)
        q.write(L['CharacterSelect.dynamic_css.alt_heap_pointer'],DATA)
        q.write(DATA+4,JOINT)
        q.write(DATA+8,JOINT+available)
        q.write(DATA+12,JOINT)
        q.run(0x800078FC,limit=1500)
        assert q.r[2]==(JOINT if available>=144 else 0)
        assert q.read(DATA+12)<=q.read(DATA+8)
    for a,b in [(0,0),(0x5000,0x5000),(0x6400,0x100),(0,0x6800)]:
        q=memory(a,b)
        q.write(LIMIT,0xffff,2)
        q.write(FREE,OBJECT)
        q.write(OBJECT+4,0)
        q.run(0x80114800,limit=1500)
        assert q.read(LIMIT,2)==(21 if max(a,b)<0x6400 else 0xffff)
    # Already registered power-ups refresh the existing controller, with
    # no new objects and no change to the owner's other graphics state.
    for k,ttl in [('Pwing',1200),('FranklinBadge',1440)]:
        name,= [s for s in PICKUPS if s.startswith(k)]
        q=fixture()
        q.r[6]=ACTOR
        key=L['Item.'+k+'.players_with_'+('pwing' if k=='Pwing' else 'franklin_badge')]
        q.write(key,OBJECT)
        q.run(L['Item.'+name],a0=FP,stop_at=0x80145C4C)
        assert q.read(key)==OBJECT and q.read(OBJECT+0x4c,2)==ttl
    # A dropped second timer must not permanently shrink anyone.
    q=fixture()
    q.write(OBJECT+0x40,FP)
    q.write(OBJECT+0x4c,25,1)
    q.write(L['Item.Lightning.lightning_routine_'],0)
    q.run(L['Item.Lightning.aerial_main_'],a0=OBJECT)
    assert q.read(OBJECT+0x4c,1)==24
    assert not any(q.read(L['Item.Lightning.shrink_timer_table']+4*p) for p in range(4))
    assert q.r[29]==STACK
    write(DEST/'pressure.json',dict(sha256=digest(DEST/'candidate/ssb64asm_extra.z64'),growth=samples))


def data_screen():
    """Use the actual compiled struct and file pointers at the sign boundary."""
    key='CharacterDataScreen.allow_infinite_characters_'
    report={}
    for old in (88,127,128,129,130,131,255):
        q=fixture()
        q.map(0x800d62e0,bytes(0x20))
        q.map(0x80116e10,image.data[0x92610:0x92610+4*131])
        q.write(MAIN+12,0x80710000)
        q.write(L[key+'.previous_char_id'],old,1)
        q.write(STACK+0x80,88)
        if old<131:
            slot=q.read(q.read(0x80116e10+4*old)+0x28)
            q.write(slot,0x80781200)
        q.traps[0x800d786c]=q.traps[0x800d782c]=q.traps[0x800d7f3c]=lambda cpu:None
        q.run(L[key],stop_at=L[key+'._return'])
        refresh=old<(131 if fixed else 128)
        assert [pc for pc,_ in q.calls]==([0x800d786c,0x800d782c] if refresh else [])+[0x800d7f3c]
        assert q.read(MAIN+12)==0x80710000 and q.r[29]==STACK
        assert q.read(L[key+'.previous_char_id'],1)==88
        if old<131:
            assert q.read(slot)==(0 if refresh else 0x80781200)
        report[str(old)]=refresh
    return report


def queue_cases():
    stock=0x800A4D0F
    slots=L['TagTeam.character_queues']
    desc=DATA
    start='TagTeam.use_character_queues_on_load_'
    next_fighter='TagTeam.load_next_char_'
    def queue():
        q=fixture()
        q.map(stock,bytes([5]))
        q.write(L['VsRemixMenu.vs_mode_flag'],2)
        q.write(L['StockMode.stockmode_table'],1)
        q.write(L['StockMode.initial_stock_count_table'],5,1)
        q.write(FP+0x14,5,1)
        q.r[3]=desc
        for n in range(24):q.write(slots+4*n,(n+1)<<24)
        return q
    report={}
    for prev in (0,1,4,5,6,127,255):
        q=queue()
        q.write(L['StockMode.previous_stock_count_table'],prev,1)
        q.run(L[start],stop_at=L[start+'._init_heaps'])
        picked=q.read(desc+0x23,1)
        report[str(prev)]=picked
        if fixed:assert picked==(6-prev if prev<=5 else 1)
    if fixed:
        for raw,expected in [(0xff000000,0),(0x1b0000ff,0),(0x1b000080,128),
                             (0x80000000,128),(0x81000000,129),(0x82000000,130)]:
            q=queue()
            q.write(L['StockMode.previous_stock_count_table'],5,1)
            q.write(slots,raw)
            q.run(L[start],stop_at=L[start+'._init_heaps'])
            assert q.read(desc+0x23,1)==expected
        # Skip stale stock indices rather than reading the neighboring port.
        for stolen,remaining,port in ((0,6,0),(0,255,0),(slots-4,5,0),(slots+96,5,0),
                                      (slots+1,5,0),(0,1,4)):
            q=queue()
            q.write(FP+13,port,1)
            q.write(FP+0x14,remaining,1)
            q.write(L['TagTeam.stolen_stocks'],stolen)
            q.run(L[next_fighter],a0=ACTOR,limit=2000)
            assert q.r[29]==STACK and not q.calls
            assert not any(slots<=x<slots+96 for x in q.reads)
        # Stolen stocks can legitimately refer to another port's last slot.
        q=queue()
        q.write(L['TagTeam.stolen_stocks'],slots+92)
        q.write(slots+92,0x58010000)
        q.run(L[next_fighter],a0=ACTOR,stop_at=L[next_fighter+'._update_costume'])
        assert q.pc==L[next_fighter+'._update_costume']
    return report


def queues(path):
    global image,L,fixed
    reports=[]
    refresh=[]
    for folder in (BASE,path):
        info=read(folder/'build.json')
        assert digest(folder/'ssb64asm_extra.z64')==info['rom_sha256']
        assert digest(folder/'symbols.log')==info['symbols_sha256']
        image=Battle(folder/'ssb64asm_extra.z64')
        L=symbols(folder/'symbols.log')
        fixed=folder!=BASE
        result=queue_cases()
        print('Stock replay',folder,result,flush=True)
        reports.append(result)
        refresh.append(data_screen())
    assert [reports[0][key] for key in ('6','127')]==[255,161]
    write(path/'queues.json',dict(sha256=info['rom_sha256'],stock_replay=reports,data_screen=refresh))

if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1' and __debug__
    run(BASE if sys.argv[1]=='before' else DEST/'candidate')
