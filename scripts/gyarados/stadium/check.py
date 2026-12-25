"""Inspect the sealed ROM and run the actual projectile and grab handlers."""
from body import *
from tests.blitz_mips import CompiledRom,Mips,symbols
from tests.test_css_preview_runtime import CssRom
from tests.css_native_files import compiled_file_table
from scripts.blitz.boot_check import audit
from scripts.drmundo import verify_animation_heap as heap
from scripts.audit_grab_wait import Capture,probe
from review import decode
import math,re
O,F,W,P,H,D,TOP,ATTR=[0x81000000+i*0x1000 for i in range(8)]
def cast(rom,L,fighter,action,facing,stick,fail=False):
    c=Mips(rom)
    c.map(O,bytes(0x10000))
    for addr,value in [(O,1000),(O+0x84,F),(O+0x74,TOP),(F+4,O),(F+8,fighter),(F+0x18,55),
      (F+0x44,facing),(F+0x918,H),(F+0x8e8,TOP),(F+0x9c8,ATTR),(H+4,O),(W,1012),
      (W+0x84,P),(W+0x74,D),(P+4,W),(P+8,O),(P+0x14,55),(P+0x18,facing),(F+0x24,action)]:
        c.write(addr,value)
    base_fx=0x80710000
    c.map(rom.word(L['GyaradosSpecials.projectile']+8),struct.pack('>I',base_fx))
    def muzzle(cpu):
        assert cpu.r[4]==H
        val=cpu.r[5]
        assert np.allclose([cpu.float_at(val+i*4) for i in range(3)],(tip-xyz[8])@R[8])
        for i,v in enumerate([facing*350,315,31]):cpu.float_at(val+4*i,v)
    c.traps[0x800EDF24]=muzzle
    launches=[];sounds=[]
    c.traps[L['FGM.play_']]=lambda cpu:sounds.append(cpu.r[4])
    def spawn(cpu):
        assert cpu.r[4]==O and cpu.r[5]==L['GyaradosSpecials.projectile']
        assert [cpu.float_at(cpu.r[6]+i*4) for i in range(3)]==[facing*350,315,0]
        launches.append(cpu.float_at(O+0x78));cpu.r[2]=0 if fail else W
    c.traps[0x801655C8]=spawn
    def tick(n):
        c.float_at(O+0x78,n)
        c.run(L['GyaradosSpecials.throw_main_'],a0=O)
    c.float_at(D+0x3c,1)
    for n in (0,1,8,9):tick(n)
    assert not launches
    c.write(F+0x1c3,stick&255,1)
    tick(10)
    c.write(F+0x1c3,0,1)
    for n in (10,11,15,16,17,21,22,23,45):tick(n)
    exit_requests=[]
    c.traps[0x800DEE54]=lambda cpu:exit_requests.append(cpu.r[4])
    tick(46)
    assert exit_requests==[O]
    assert launches==[10,16,22] and len(sounds)==int(not fail)
    if fail:return
    vx,vy=c.float_at(P+0x20),c.float_at(P+0x24)
    assert vx==108*facing and vy==(0 if abs(stick)<=12 else .75*stick),(vx,vy)
    assert c.read(P+0x268)==29
    from plasma import cel,CELLS
    cells=[rom.word(L['GyaradosSpecials.fire_cells']+i*4) for i in range(CELLS)]
    assert len(set(cells))==CELLS
    assert c.read(D+0x50)==base_fx+cells[0]
    for n in range(1,30):
        c.run(L['GyaradosSpecials.projectile_main_'],a0=W)
        assert c.r[2]==int(n==29)
        assert c.read(D+0x50)==base_fx+cells[cel(n-1)]
        pitch=vy*(.009232-.000000218*vy*vy)
        assert abs(pitch-math.atan(vy/108))<.002
        assert abs(c.float_at(D+0x38)-(pitch if facing>0 else math.pi-pitch))<.0001
        assert c.float_at(D+0x34)==0
        assert c.float_at(D+0x3c)==1
    assert c.read(P+0x268)==0
    c.run(L['GyaradosSpecials.remove_'],a0=W)
    assert c.r[2]==1
    return [action,facing,stick,vx,vy]
def exits(rom,L,kind,folder):
    traces=[]
    for air in (0,1):
        for cmd,action in [('throw',228+air),('beam',230+air),('vault',235+air*3)]:
            for stick in ((-100,-36,0,36,100) if cmd=='vault' else (0,)):
                c=Mips(rom);c.map(O,bytes(0x10000))
                for ptr,value in [(O+0x84,F),(F+4,O),(F+8,kind),(F+0x14c,air),
                                   (F+0x9c8,ATTR),(ATTR+0x64,3),(F+0x4c,0xc2200000)]:
                    c.write(ptr,value)
                c.write(F+0x1c2,stick&255,1)
                def status(cpu):
                    assert cpu.r[4]==O and cpu.r[5]==action
                    cpu.write(F+0x24,action)
                def airborne(cpu):
                    assert cpu.r[4]==F
                    cpu.write(F+0x14c,1);cpu.write(F+0x148,1,1)
                done=[]
                c.traps[0x800E6F24]=status
                c.traps[0x800DEEC8]=airborne
                c.traps[0x800DEE54]=lambda cpu:done.append(('normal',cpu.r[4]))
                c.traps[0x801438F0]=lambda cpu:done.append(('helpless',cpu.r[4]))
                label='GyaradosRecovery.' if cmd=='vault' else 'GyaradosSpecials.'+cmd+'_'
                if cmd=='beam' and air:
                    c.map(L['GyaradosSpecials.stalled'],bytes(16))
                c.run(L[label+('air_' if air else 'ground_')],a0=O)
                if cmd=='beam' and air:
                    assert c.float_at(F+0x4c)==0
                    c.float_at(F+0x4c,-38)
                    c.run(L[label+'air_'],a0=O)
                    assert c.float_at(F+0x4c)==-38
                    c.traps[0x800DEE98]=lambda cpu:cpu.write(F+0x14c,0)
                    c.run(L['GyaradosSpecials.land_'],a0=O)
                    assert not c.read(L['GyaradosSpecials.stalled'])
                    c.write(F+0x14c,1)
                    c.run(L[label+'air_'],a0=O)
                    assert c.float_at(F+0x4c)==0
                def tick(v):
                    c.float_at(O+0x78,v)
                    c.run(L[label+'main_'],a0=O)
                tick(0);tick(6)
                if cmd=='vault':
                    assert c.float_at(F+0x4c)==0
                    tick(7)
                    assert c.read(F+0x148,1)==3 and c.read(F+0x14c)==1
                    vx=c.float_at(F+0x48);vy=c.float_at(F+0x4c)
                    assert abs(vx-.72*max(-80,min(stick,80)))<.0001 and vy==102
                    c.float_at(F+0x4c,41)
                    tick(7);tick(15)
                    assert c.float_at(F+0x4c)==41 and not done
                    # Simulate a common terminal-velocity clamp. The actual
                    # compiled aerial callback must still own the vertical arc.
                    c.traps[0x800D90E0]=lambda cpu:cpu.float_at(F+0x4c,-60)
                    for frame,speed_y in [(8,96),(16,48),(18,36),(20,24),(23,6),(24,-60),(39,-60)]:
                        tick(frame)
                        c.run(L['GyaradosRecovery.physics_'],a0=O)
                        assert c.float_at(F+0x4c)==speed_y,(frame,c.float_at(F+0x4c))
                    if stick==0:
                        def ground(cpu):
                            assert cpu.r[4]==F
                            cpu.write(F+0x14c,0)
                        def land(cpu):
                            assert cpu.r[4]==O and cpu.r[5]==0 and cpu.r[6]==0x3f800000
                            assert not cpu.read(F+0x14c)
                            done.append(('landing',O))
                        c.traps[0x800DEE98]=ground
                        c.traps[0x80142E3C]=land
                        c.run(L['GyaradosRecovery.land_'],a0=O)
                        assert done==[('landing',O)]
                    else:
                        tick(40)
                        assert done==[('helpless',O)]
                    traces.append([cmd,air,stick,vx,vy,done[0][0]])
                elif cmd=='beam':
                    assert c.read(F+0x17c)==0
                    tick(27);tick(65)
                    assert c.read(F+0x17c)==1 and not done
                    tick(66)
                    assert done==[('normal',O)]
                    traces.append([cmd,air,'exit'])
                else:
                    c.write(F+0x24,10)
                    tick(10);tick(46)
                    assert not done and not c.read(F+0x17c)
                    traces.append([cmd,air,'interrupted'])
    write(folder/'exits.json',traces)
    print('Up B launch and helpless requests, Down B exits and interrupted Neutral B passed.')
def presentation(image,rom,L,base,kind,folder):
    fgm=int.from_bytes(image.block(L['CharacterSelect.fgm_table']+kind*2,2),'big')
    main=bytes(compiled_file_table(image)[image.word(base)].extract('data'))
    death=struct.unpack_from('>3H',main,image.word(base+0x60)+0xb4)
    assert len(set(death))==1 and 0x500<death[0]<0x7f80 and death[0]!=fgm,death
    result=image.word(L['Character.winner_fgm.table']+kind*4)
    ptr=image.word(L['Character.str_winner_ptr.table']+kind*4)
    assert image.block(ptr,9).upper()==b'GYARADOS\0'
    assert fgm==result and fgm>0x500,(hex(fgm),hex(result))
    # Follow the cartridge sound tables as in the Achilles name audit.
    word=lambda i:struct.unpack_from('>I',image.data,i)[0]
    fm,sm,ctl,raw=[word(k) for k in (0x3d798,0x3d790,0x3d750,0x3d754)]
    count=struct.unpack_from('>H',image.data,word(0x3d768)+2)[0]
    delta=(((count+1)*8+15)&0xfff0)-0x35c0
    block=image.block(0x80076d50+delta+word(fm+4*(fgm+1)),17)
    assert block[:3]==bytes.fromhex('de00d1') and block[-1]==0xd0,block.hex()
    sfx=int.from_bytes(block[3:5],'big')&0x7fff
    art=image.block(0x80073f80+delta+word(sm+4*(sfx+1)),13)
    sample=int.from_bytes(art[1:3],'big')&0x7fff
    bank=0x8004d9f0
    at=bank+word(ctl+0x28+4*sample)
    desc=bank+image.word(at+8)
    offset,n,_,loop,book,_=struct.unpack('>6I',image.block(desc,24))
    encoded=(PKG/'sounds/announcer.aifc').read_bytes()
    assert image.data[raw+offset:raw+offset+n]==encoded[256:] and not loop
    assert image.block(bank+book+8,128)==encoded[0x70:0xf0]
    rows=[[int(k,16) for k in line.split(',')] for line in
          re.findall(r'^    dw (0x[0-9a-f]+(?:,0x[0-9a-f]+){16,17})$',(PKG/'GyaradosCoats.asm').read_text(),re.M)]
    assert len(rows)==4
    base_model=0x80700000
    assert image.word(L['Character.on_action_changed.table']+kind*4)==L['GyaradosCoats.changed_']
    for color in range(5):
        c=Mips(rom)
        c.map(O,bytes(0x10000))
        c.map(L['GyaradosSpecials.stalled'],bytes(16))
        c.map(image.word(base+0x34),struct.pack('>I',base_model))
        c.write(O+0x84,F);c.write(F+4,O);c.write(F+8,kind);c.write(F+16,color,1)
        from costumes import JOINTS
        parts=[(j,H+j*0x100) for j in JOINTS if len(rows[0])==18 or j!=4]
        for j,obj in parts:
            c.write(F+0x8f8+j*4,obj);c.write(obj+4,O)
        c.r[5]=10
        c.run(L['GyaradosCoats.changed_'],a0=F)
        expected=[base_model+k for k in rows[color]] if color<4 else [0]*len(parts)
        actual=[c.read(obj+0x50) for j,obj in parts]
        assert expected==actual,(color,expected,actual)
    print('Costume pointers, CSS and results call passed.',hex(fgm))
    write(folder/'presentation.json',dict(name='Gyarados',fgm=hex(fgm),sample=sample,
          bytes=n,ko_fgm=hex(death[0]),costumes=rows,out_of_range_ignored=True))
def accessories(rom,image,L,base,kind,folder):
    import magic
    from scripts.blitz_humanoid.profile import target
    blob=(PKG/'character.bin').read_bytes()
    at={k:int(x,16) for k,x in re.findall(r'constant (BEAM|BREATH|SURGE|EMPTY)\(0x([0-9a-f]+)\)',(PKG/'GyaradosCoats.asm').read_text())}
    for name in ('beam','breath','surge'):
        assert list(magic.triangles(blob,at[name.upper()]))==list(magic.local_geometry(name))
    assert blob[at['EMPTY']:at['EMPTY']+8]==bytes.fromhex('df00000000000000')
    d=profile['descriptor']
    for lod in ('high_offset','low_offset'):
        assert target(blob,d[lod]+14*d['stride_bytes']+4)==at['EMPTY']
    # Switch between two actors that share the file but own different DObjs.
    c=Mips(rom); c.map(O,bytes(0x10000))
    c.map(L['GyaradosSpecials.stalled'],bytes(16))
    bind=image.word(base+0x34);model=0x80700000
    c.map(bind,struct.pack('>I',model))
    for o,f,part in ((O,F,H),(W,P,D)):
        c.write(o+0x84,f);c.write(f+4,o);c.write(f+8,kind)
        c.write(f+0x930,part);c.write(part+4,o);c.write(part+0x50,model+at['EMPTY'])
    from costumes import JOINTS
    # Reselect idle after moving. Every visible joint needs a live display
    # in both detail tables and after each player's costume callback.
    tables=read(OUT/'coats.json')
    for i,j in enumerate(JOINTS):
        for lod in ('high_offset','low_offset'):
            assert target(blob,d[lod]+j*d['stride_bytes']+4)==tables[0][i]
        ptr=0x81008000+256*j
        c.write(F+0x8f8+4*j,ptr);c.write(ptr+4,O)
    for coat in range(4):
        c.write(F+0x10,coat,1)
        for status in (0x10,0xA):
            c.r[5]=status
            c.run(L['GyaradosCoats.changed_'],a0=F)
            for i,j in enumerate(JOINTS):
                ptr=c.read(F+0x8f8+4*j)
                assert c.read(ptr+0x50)==model+tables[coat][i]
                assert tables[coat][i]!=at['EMPTY']
    trace=[]
    for f,act,left,right in [(F,235,'SURGE','EMPTY'),(P,231,'SURGE','BEAM'),
          (F,73,'EMPTY','BEAM'),(P,10,'EMPTY','EMPTY'),(F,230,'BEAM','EMPTY'),
          (P,238,'BEAM','SURGE'),(F,228,'BREATH','SURGE'),(P,229,'BREATH','BREATH'),(F,73,'EMPTY','BREATH'),(P,73,'EMPTY','EMPTY')]:
        c.r[5]=act
        c.run(L['GyaradosCoats.changed_'],a0=f)
        assert [c.read(obj+0x50) for obj in (H,D)]==[model+at[left],model+at[right]]
        trace.append([act,left,right])
    c.write(H+4,W);c.r[5]=235
    c.run(L['GyaradosCoats.changed_'],a0=F)
    assert c.read(H+0x50)==model+at['EMPTY']
    stats={}
    for s in ('BEAM_GROUND','BEAM_AIR','RAGE_GROUND','RAGE_AIR'):
        w=decode(s)
        size=np.linalg.norm(w[:,14,:3,0],axis=1)
        assert size[0]<.01 and size[-1]<.01 and min(size[13:32] if s.startswith('BEAM') else size[15:21])>.99
        mouth=w[:,8]@np.r_[(tip-xyz[8])@R[8],1] if s.startswith('RAGE') else w[:,1,:,3]
        delta=np.linalg.norm(mouth-w[:,14,:,3],axis=1)
        assert delta.max()<4,delta.max()
        stats[s]=dict(peak=float(size.max()),mouth_gap=float(delta.max()))
    write(folder/'props.json',dict(offsets=at,states=trace,actions=stats))
    print('Water sockets, interruption and mirror separation passed.')
def check(folder):
    info=read(folder/'build.json')
    r=next(folder.glob('*.z64'));s=folder/'logfile.log'
    assert info['sha256']==sha(r)
    assert info['inputs']=={str(f.relative_to(PKG)):sha(f) for f in PKG.rglob('*') if f.is_file()}
    rom=CompiledRom(r);image=CssRom(r);L=symbols(s)
    base=L['Character.GYARADOS_character_struct'];kind=image.fighter_id(base)
    assert kind==int(info['fighter_id'],16)
    for side in ('ground','air'):
        for cmd,entry in [('nsp','GyaradosSpecials.throw_'),('dsp','GyaradosSpecials.beam_'),('usp','GyaradosRecovery.')]:
            assert image.word(L['Character.'+side+'_'+cmd+'.table']+kind*4)==L[entry+side+'_']
    cases=[cast(rom,L,kind,a,f,v) for a in (0xe4,0xe5) for f in (-1,1) for v in (-80,-39,-12,0,12,29,80)]
    cast(rom,L,kind,0xe5,-1,45,True)
    write(folder/'cast.json',cases)
    print('Six special inputs, 28 aim cases and a failed allocation passed.')
    from scripts import audit_grab_wait as audit_grabs
    cpu_type=audit_grabs.ThrowCPU
    class LocalGrabCPU(cpu_type):
        def __init__(self,*args):
            super().__init__(*args)
            self.map(L['GyaradosSpecials.stalled'],bytes(16))
    audit_grabs.ThrowCPU=LocalGrabCPU
    try:dispatch=probe(Capture(r,image.source),L,kind)
    finally:audit_grabs.ThrowCPU=cpu_type
    assert not dispatch['recursive'] and dispatch['exit']=='0x0'
    assert int(dispatch['input'],16)==L['GyaradosGrabs.wait_interrupt_']
    for case,requests in dispatch['cases'].items():
        assert len(requests)==1 and int(requests[0][0],16)==(170 if case.endswith('back') else 169)
    write(folder/'grabs.json',dispatch)
    print('Compiled throw input and status exits passed.')
    exits(rom,L,kind,folder)
    presentation(image,rom,L,base,kind,folder)
    accessories(rom,image,L,base,kind,folder)
    if '--cpu' in sys.argv:return
    table=compiled_file_table(image)
    files={k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(folder/'File.asm').read_text())}
    assert image.word(L['CharacterSelect.selection_action_table']+kind*4)==0x10004
    menu=image.word(base+0x68)
    for i,name in enumerate(['IDLE','MENU_VICTORY_1','MENU_VICTORY_2','MENU_SELECTED','MENU_SELECTED','MENU_LOSE']):
        assert image.word(menu+12*i)==files['GYARADOS_ANIM_'+name]
        assert image.word(menu+12*i+4)==L['GyaradosMenuData.quiet']
        assert image.word(menu+12*i+8)==1
    for fn,off in [('main.bin',0),('character.bin',12),('rage.bin',20)]:
        assert bytes(table[image.word(base+off)].extract('data'))==(OUT/'workspace/build/extra_characters/Gyarados'/fn).read_bytes(),fn
    # Check the linked display lists as extracted from this ROM.
    import magic,plasma
    from scripts.blitz_humanoid.profile import chain,target
    raw=bytes(table[image.word(base+20)].extract('data'))
    linkpoints=chain(raw,0)
    counts=[]
    fields=[0]
    for i in range(plasma.CELLS):
        offset=rom.word(L['GyaradosSpecials.fire_cells']+4*i)
        if i==0:assert target(raw,0)==offset
        actual=list(magic.triangles(raw,offset))
        expected=[([v for v,c in tri],tuple(tri[0][1][:3])) for tri in plasma.frame(i)]
        assert actual==expected,(i,len(actual))
        counts.append(len(actual))
        pc=offset
        while raw[pc]!=0xdf:
            if raw[pc]==1:
                count=(int.from_bytes(raw[pc:pc+4],'big')>>12)&255
                assert 0<count<=32 and target(raw,pc+4)+count*16<=offset
                fields.append(pc+4)
            pc+=8
    assert linkpoints==fields and len(fields)<1+sum(counts)
    write(folder/'water.json',dict(triangles=counts,relocations=len(linkpoints)))
    for f in (PKG/'animations').glob('*.bin'):
        assert bytes(table[files['GYARADOS_ANIM_'+f.stem]].extract('data'))==f.read_bytes(),f.name
    actions=read(PKG/'animation_sources.json')['bindings']
    for n,row in actions.items():decode(n,row)
    for a,n in [(228,'RAGE_GROUND'),(229,'RAGE_AIR'),(230,'BEAM_GROUND'),(231,'BEAM_AIR'),(235,'USP_GROUND'),(238,'USP_AIR')]:
        idx=image.word(L['Character.GYARADOS_action_array']+(a-220)*20)>>22
        assert image.word(image.word(base+0x64)+12*idx)==files['GYARADOS_ANIM_'+n]
    idle=image.word(base+0x64)+4*12
    assert image.word(idle)==files['GYARADOS_ANIM_IDLE']
    assert image.word(idle+4)==L['GyaradosMenuData.quiet']
    assert image.word(L['GyaradosMenuData.quiet'])==0
    for act,name in [(58,'FALL_SPECIAL'),(59,'LANDING_SPECIAL')]:
        idx=image.word(0x80128DD8+act*20)>>22
        param=image.word(base+0x64)+idx*12
        assert image.word(param)==files['GYARADOS_ANIM_'+name]
        assert image.word(param+4)==L['GyaradosRecoveryData.'+name.lower()]
    print('Model, water, 67 actions and 159 inherited resources matched.')
    write(folder/'boot.json',audit(r,s))
    # The shared allocation test identifies its subject by a single symbol.
    # Select Gyarados's real address while keeping every compiled allocation intact.
    labels=heap.symbols
    def selected(p):
        d=labels(p);d['Character.DRMUNDO_character_struct']=d['Character.GYARADOS_character_struct'];return d
    heap.symbols=selected
    try:memory=heap.verify(r,s)
    finally:heap.symbols=labels
    assert int(memory['fighter_id'],16)==kind and memory['all_motion_and_menu_bindings_accounted']
    memory['schema']='gyarados-native-allocation-v1';write(folder/'allocation.json',memory)
    print('Offline boot and allocation passed:',memory['complete_motion_heap_bytes'])
if __name__=='__main__':
    lease();check(OUT/sys.argv[1])
