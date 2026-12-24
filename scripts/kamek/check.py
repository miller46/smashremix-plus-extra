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
      (F+0x44,facing),(F+0x928,H),(F+0x8e8,TOP),(F+0x9c8,ATTR),(H+4,O),(W,1012),
      (W+0x84,P),(W+0x74,D),(P+4,W),(P+8,O),(P+0x14,55),(P+0x18,facing),(F+0x24,action)]:
        c.write(addr,value)
    def muzzle(cpu):
        assert cpu.r[4]==H
        val=cpu.r[5]
        assert np.allclose([cpu.float_at(val+i*4) for i in range(3)],(tip-xyz[12])@R[12])
        for i,v in enumerate([facing*350,315,31]):cpu.float_at(val+4*i,v)
    c.traps[0x800EDF24]=muzzle
    launches=[];sounds=[]
    c.traps[L['FGM.play_']]=lambda cpu:sounds.append(cpu.r[4])
    def spawn(cpu):
        assert cpu.r[4]==O and cpu.r[5]==L['KamekSpecials.projectile']
        assert [cpu.float_at(cpu.r[6]+i*4) for i in range(3)]==[facing*350,315,0]
        launches.append(cpu.float_at(O+0x78));cpu.r[2]=0 if fail else W
    c.traps[0x801655C8]=spawn
    def tick(n):
        c.float_at(O+0x78,n)
        c.run(L['KamekSpecials.throw_main_'],a0=O)
    c.float_at(D+0x3c,1)
    for n in (0,1,8,13):tick(n)
    assert not launches
    c.write(F+0x1c3,stick&255,1)
    for n in (14,14,15,27,45):tick(n)
    exit_requests=[]
    c.traps[0x800DEE54]=lambda cpu:exit_requests.append(cpu.r[4])
    tick(46)
    assert exit_requests==[O]
    assert launches==[14] and len(sounds)==int(not fail)
    if fail:return
    vx,vy=c.float_at(P+0x20),c.float_at(P+0x24)
    assert vx==54*facing and vy==(0 if abs(stick)<=12 else .375*stick),(vx,vy)
    assert c.read(P+0x268)==1200
    expected=np.float32(0);speed=np.float32(-facing*math.pi/22.5)
    for n in range(1,1201):
        c.run(L['KamekSpecials.projectile_main_'],a0=W)
        assert c.r[2]==int(n==1200)
        expected=np.float32(expected+speed)
        assert abs(c.float_at(D+0x38)-expected)<.00006
        assert c.float_at(D+0x3c)==1
    assert c.read(P+0x268)==0
    c.run(L['KamekSpecials.remove_'],a0=W)
    assert c.r[2]==1
    return [action,facing,stick,vx,vy]
def exits(rom,L,kind,folder):
    traces=[]
    for air in (0,1):
        for cmd,action in [('throw',228+air),('hex',230+air),('vault',235+air*3)]:
            for stick in ((-100,-36,0,36,100) if cmd=='vault' else (0,)):
                c=Mips(rom);c.map(O,bytes(0x10000))
                for ptr,value in [(O+0x84,F),(F+4,O),(F+8,kind),(F+0x14c,air),
                                   (F+0x9c8,ATTR),(ATTR+0x64,2),(F+0x4c,0xc2200000)]:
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
                label='KamekRecovery.' if cmd=='vault' else 'KamekSpecials.'+cmd+'_'
                c.run(L[label+('air_' if air else 'ground_')],a0=O)
                def tick(v):
                    c.float_at(O+0x78,v)
                    c.run(L[label+'main_'],a0=O)
                tick(0);tick(6)
                if cmd=='vault':
                    assert c.float_at(F+0x4c)==0
                    tick(7)
                    assert c.read(F+0x148,1)==2 and c.read(F+0x14c)==1
                    vx=c.float_at(F+0x48);vy=c.float_at(F+0x4c)
                    assert abs(vx-.66*max(-80,min(stick,80)))<.0001 and vy==90
                    c.float_at(F+0x4c,41)
                    tick(7);tick(39)
                    assert c.float_at(F+0x4c)==41 and not done
                    tick(40)
                    assert done==[('helpless',O)]
                    traces.append([cmd,air,stick,vx,vy])
                elif cmd=='hex':
                    assert c.read(F+0x17c)==0
                    tick(7);tick(21)
                    assert c.read(F+0x17c)==1 and not done
                    tick(22)
                    assert done==[('normal',O)]
                    traces.append([cmd,air,'exit'])
                else:
                    c.write(F+0x24,10)
                    tick(14);tick(46)
                    assert not done and not c.read(F+0x17c)
                    traces.append([cmd,air,'interrupted'])
    write(folder/'exits.json',traces)
    print('Up B launch and helpless requests, Down B exits and interrupted Neutral B passed.')
def presentation(image,rom,L,base,kind,folder):
    fgm=int.from_bytes(image.block(L['CharacterSelect.fgm_table']+kind*2,2),'big')
    result=image.word(L['Character.winner_fgm.table']+kind*4)
    ptr=image.word(L['Character.str_winner_ptr.table']+kind*4)
    assert image.block(ptr,6).upper()==b'KAMEK\0'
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
          re.findall(r'^    dw (0x[0-9a-f]+,0x[0-9a-f]+,0x[0-9a-f]+)$',(PKG/'KamekCoats.asm').read_text(),re.M)]
    assert len(rows)==6
    base_model=0x80700000
    assert image.word(L['Character.on_action_changed.table']+kind*4)==L['KamekCoats.changed_']
    for color in range(7):
        c=Mips(rom)
        c.map(O,bytes(0x10000))
        c.map(image.word(base+0x34),struct.pack('>I',base_model))
        c.write(O+0x84,F);c.write(F+4,O);c.write(F+8,kind);c.write(F+16,color,1)
        parts=[(j,H+j*0x100) for j in (2,4,10)]
        for j,obj in parts:
            c.write(F+0x8f8+j*4,obj);c.write(obj+4,O)
        c.r[5]=10
        c.run(L['KamekCoats.changed_'],a0=F)
        expected=[base_model+k for k in rows[color]] if color<6 else [0]*3
        actual=[c.read(obj+0x50) for j,obj in parts]
        assert expected==actual,(color,expected,actual)
    print('Costume pointers, CSS and results call passed.',hex(fgm))
    write(folder/'presentation.json',dict(name='Kamek',fgm=hex(fgm),sample=sample,
          bytes=n,costumes=rows,out_of_range_ignored=True))
def accessories(rom,image,L,base,kind,folder):
    import magic
    from scripts.blitz_humanoid.profile import target
    blob=(PKG/'character.bin').read_bytes()
    at={k:int(x,16) for k,x in re.findall(r'constant (BROOM|SIGIL|EMPTY)\(0x([0-9a-f]+)\)',(PKG/'KamekCoats.asm').read_text())}
    for name in ('broom','sigil'):
        assert list(magic.triangles(blob,at[name.upper()]))==list(magic.local_geometry(name))
    assert blob[at['EMPTY']:at['EMPTY']+8]==bytes.fromhex('df00000000000000')
    d=profile['descriptor']
    for lod in ('high_offset','low_offset'):
        assert target(blob,d[lod]+14*d['stride_bytes']+4)==at['EMPTY']
    # Switch between two actors that share the file but own different DObjs.
    c=Mips(rom); c.map(O,bytes(0x10000))
    bind=image.word(base+0x34);model=0x80700000
    c.map(bind,struct.pack('>I',model))
    for o,f,part in ((O,F,H),(W,P,D)):
        c.write(o+0x84,f);c.write(f+4,o);c.write(f+8,kind)
        c.write(f+0x930,part);c.write(part+4,o);c.write(part+0x50,model+at['EMPTY'])
    trace=[]
    for f,act,left,right in [(F,235,'BROOM','EMPTY'),(P,231,'BROOM','SIGIL'),
          (F,73,'EMPTY','SIGIL'),(P,10,'EMPTY','EMPTY'),(F,230,'SIGIL','EMPTY'),
          (P,238,'SIGIL','BROOM'),(F,228,'EMPTY','BROOM'),(P,73,'EMPTY','EMPTY')]:
        c.r[5]=act
        c.run(L['KamekCoats.changed_'],a0=f)
        assert [c.read(obj+0x50) for obj in (H,D)]==[model+at[left],model+at[right]]
        trace.append([act,left,right])
    c.write(H+4,W);c.r[5]=235
    c.run(L['KamekCoats.changed_'],a0=F)
    assert c.read(H+0x50)==model+at['EMPTY']
    stats={}
    for s in ('USP_AIR','USP_GROUND','HEX_GROUND','HEX_AIR'):
        w=decode(s)
        size=np.linalg.norm(w[:,14,:3,0],axis=1)
        assert size[0]<.01 and size[-1]<.01 and size[8]>.99
        stats[s]=dict(peak=float(size.max()))
        if s.startswith('USP'):
            grip=w[7:30,14]@np.array([0,12,187,1])
            delta=np.linalg.norm(grip-w[7:30,6,:,3],axis=1)
            stats[s]['peak_grip_offset']=float(delta.max())
            assert delta.max()<3,delta
    write(folder/'props.json',dict(offsets=at,states=trace,actions=stats))
    print('Native prop selection, interruption, mirror separation and broom grip passed.')
def check(folder):
    info=read(folder/'build.json')
    r=next(folder.glob('*.z64'));s=folder/'logfile.log'
    assert info['sha256']==sha(r)
    assert info['inputs']=={str(f.relative_to(PKG)):sha(f) for f in PKG.rglob('*') if f.is_file()}
    rom=CompiledRom(r);image=CssRom(r);L=symbols(s)
    base=L['Character.KAMEK_character_struct'];kind=image.fighter_id(base)
    assert kind==int(info['fighter_id'],16)
    for side in ('ground','air'):
        for cmd,entry in [('nsp','KamekSpecials.throw_'),('dsp','KamekSpecials.hex_'),('usp','KamekRecovery.')]:
            assert image.word(L['Character.'+side+'_'+cmd+'.table']+kind*4)==L[entry+side+'_']
    cases=[cast(rom,L,kind,a,f,v) for a in (0xe4,0xe5) for f in (-1,1) for v in (-80,-39,-12,0,12,29,80)]
    cast(rom,L,kind,0xe5,-1,45,True)
    write(folder/'cast.json',cases)
    print('Six special inputs, 28 aim cases and a failed allocation passed.')
    dispatch=probe(Capture(r,image.source),L,kind)
    assert not dispatch['recursive'] and dispatch['exit']=='0x0'
    assert int(dispatch['input'],16)==L['KamekGrabs.wait_interrupt_']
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
        assert image.word(menu+12*i)==files['KAMEK_ANIM_'+name]
        assert image.word(menu+12*i+4)==L['KamekMenuData.quiet']
        assert image.word(menu+12*i+8)==1
    for fn,off in [('main.bin',0),('character.bin',12),('glyph.bin',20)]:
        assert bytes(table[image.word(base+off)].extract('data'))==(OUT/'workspace/build/extra_characters/Kamek'/fn).read_bytes(),fn
    for f in (PKG/'animations').glob('*.bin'):
        assert bytes(table[files['KAMEK_ANIM_'+f.stem]].extract('data'))==f.read_bytes(),f.name
    actions=read(PKG/'animation_sources.json')['bindings']
    for n,row in actions.items():decode(n,row)
    for a,n in [(228,'GLYPH_GROUND'),(229,'GLYPH_AIR'),(230,'HEX_GROUND'),(231,'HEX_AIR'),(235,'USP_GROUND'),(238,'USP_AIR')]:
        idx=image.word(L['Character.KAMEK_action_array']+(a-220)*20)>>22
        assert image.word(image.word(base+0x64)+12*idx)==files['KAMEK_ANIM_'+n]
    print('Model, spell, 67 actions and 159 inherited resources matched.')
    write(folder/'boot.json',audit(r,s))
    # The shared allocation test identifies its subject by a single symbol.
    # Select Kamek's real address while keeping every compiled allocation intact.
    labels=heap.symbols
    def selected(p):
        d=labels(p);d['Character.DRMUNDO_character_struct']=d['Character.KAMEK_character_struct'];return d
    heap.symbols=selected
    try:memory=heap.verify(r,s)
    finally:heap.symbols=labels
    assert int(memory['fighter_id'],16)==kind and memory['all_motion_and_menu_bindings_accounted']
    memory['schema']='kamek-native-allocation-v1';write(folder/'allocation.json',memory)
    print('Offline boot and allocation passed:',memory['complete_motion_heap_bytes'])
if __name__=='__main__':
    lease();check(OUT/sys.argv[1])
