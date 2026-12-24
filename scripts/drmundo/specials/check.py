"""Check the actual scoped ROM with bounded native CPU fixtures and explicit service boundaries."""
from build import *
from tests.blitz_mips import CompiledRom,Mips,symbols,float_word
from tests.test_css_preview_runtime import CssRom
from tests.css_native_files import compiled_file_table
from scripts.blitz.boot_check import audit
from scripts.drmundo.verify_animation_heap import verify
import math,struct

O,F,W,P,H,D,TOP,ATTR= [0x81000000+i*0x1000 for i in range(8)]
MODEL=0x80700000
def test_grip():
    fitted='effects' in json.loads((PKG/'source-manifest.json').read_bytes())['specials']
    assert fitted==('DrMundoSpecials.tilt' in L)
    samples={}
    info=json.loads((PKG/'source-manifest.json').read_bytes())['specials']['hand']
    generated=(WORK/'build/extra_characters/DrMundo/main.asm').read_text()
    swish=int(re.search(r'constant CLEAVER\(0x([0-9A-Fa-f]+)\)',generated)[1],16)
    armed=MODEL+info['armed'];empty=MODEL+info['empty']
    for facing in (-1,1):
        for action in (0xE4,0xE5):
            c=fixture()
            c.map(image.word(base+0x34),struct.pack('>I',MODEL))
            c.write(H+0x50,armed)
            c.write(F+0x24,action)
            c.write(P+0x18,facing)
            c.write(D+0x3c,0x8100ff00) # scale XObj marker, never a rotation
            c.write(F+0x44,facing)
            c.write(P+0x278,L['DrMundoSpecials.projectile_main_'])
            def muzzle(cpu):
                assert cpu.r[4]==H
                v=cpu.r[5]
                source=json.loads((PKG/'source-manifest.json').read_bytes())['projectile_source']
                assert [cpu.float_at(v+j*4) for j in range(3)]==source['native_hand_local_muzzle']
                for j,value in enumerate([facing*350,482,89]):
                    cpu.float_at(v+j*4,value)
            c.traps[0x800EDF24]=muzzle
            launches=[]
            sounds=[]
            c.traps[L['FGM.play_']]=lambda cpu:sounds.append(cpu.r[4])
            def spawn(cpu):
                assert (cpu.r[4],cpu.r[5],cpu.r[17])==(O,L['DrMundoSpecials.projectile'],F)
                assert [cpu.float_at(cpu.r[6]+j*4) for j in range(3)]==[facing*350,482,0]
                launches.append(cpu.float_at(O+0x78));cpu.r[2]=W
            c.traps[0x801655C8]=spawn
            def tick(n):
                c.float_at(O+0x78,n)
                c.run(L['DrMundoSpecials.throw_main_'],a0=O)
            for n in [0,1,10,13]:tick(n)
            assert not launches and not sounds and c.read(H+0x50)==armed
            for n in [14,14,15,19,45]:tick(n)
            assert launches==[14] and c.read(H+0x50)==empty and c.read(F+0x9fc)==L['MundoHand.tick_']
            assert sounds==[swish]
            c.write(0x80046704,0)
            for t in [14,16,23,24]:
                c.float_at(O+0x78,t)
                c.run(L['MundoHand.tick_'],a0=O)
                assert c.read(H+0x50)==(armed if t==24 else empty)
            c.write(0x80046704,W)
            c.run(L['MundoHand.release_'],a0=O)
            assert c.float_at(P+0x20)==65*facing and c.read(P+0x268)==70
            def rotation(n):
                xyz=[c.float_at(D+k) for k in (0x30,0x34,0x38)]
                if fitted:
                    assert c.read(D+0x3c)==0x8100ff00
                    assert abs(xyz[0]-math.sin(n*math.pi/8)*math.pi/20)<1e-6
                    assert abs(xyz[1]-(math.pi if facing<0 else 0))<1e-6
                    assert abs(xyz[2]+facing*math.radians(3+20*n))<.00006
                else:
                    # Historical M04–M08b: the attempted turn is outside
                    # the Euler vector and the visible roll stays constant.
                    assert abs(xyz[2]-(math.pi if facing<0 else 0))<1e-6
                    assert abs(c.float_at(D+0x3c)+n*facing*math.pi/6)<.00005
                return xyz
            turns=[rotation(0)]
            for n in range(1,71):
                c.run(L['DrMundoSpecials.projectile_main_'],a0=W)
                turns.append(rotation(n))
                assert c.r[2]==int(n==70)
            side='left' if facing<0 else 'right'
            assert samples.setdefault(side,turns)==turns
            c.run(L['MundoHand.tick_'],a0=O)
            assert c.read(H+0x50)==empty
            # Two simultaneous projectiles. Removal, reflection and player reuse.
            c.write(W+4,W+0x100);c.write(W+0x184,P+0x400)
            c.write(P+0x408,O);c.write(P+0x414,55);c.write(P+0x678,L['DrMundoSpecials.projectile_main_'])
            c.write(P+8,0x81009000)
            c.run(L['MundoHand.tick_'],a0=O)
            assert c.read(H+0x50)==empty
            c.write(P+0x414,56)
            c.run(L['MundoHand.tick_'],a0=O)
            assert c.read(H+0x50)==armed and not c.read(F+0x9fc)
            for act in [0xBE,0xD2,0xE4,0xE5]:
                c.run(L['MundoHand.release_'],a0=O)
                assert c.read(H+0x50)==empty
                c.r[5]=act;c.run(L['MundoHand.changed_'],a0=F)
                assert c.read(H+0x50)==armed
            c.traps[0x801655C8]=lambda cpu:cpu.r.__setitem__(2,0)
            c.run(L['DrMundoSpecials.fire_'],a0=O)
            assert c.read(H+0x50)==armed and sounds==[swish]
            c.write(P+8,O);c.write(F+0x44,-facing);c.write(F+0x850,H)
            c.traps[0x8001863C]=lambda cpu:cpu.f.__setitem__(0,float_word(math.atan2(c.float_at(P+0x24),c.float_at(P+0x20))))
            c.run(0x80168A14,a0=W)
            assert c.float_at(P+0x20)==-65*facing
    if fitted:
        (OUT/sys.argv[1]/'rotation.json').write_text(json.dumps(samples,indent=2))
    print('Cleaver release, failure, overlap, rearm, 280 transform samples, expiry and reflection passed.')

def fixture():
    c=Mips(rom)
    c.map(O,bytes(0x10000))
    c.map(0x800466fc,bytes(16))
    for addr,value in [(0x800466fc,O),(0x80046704,W),(O,1000),(O+0x84,F),(O+0x74,TOP),
        (F+4,O),(F+8,kind),(F+0x18,55),(F+0x44,1),(F+0x928,H),(F+0x8e8,TOP),(F+0x9c8,ATTR),
        (ATTR+0x64,2),(H+4,O),(W,1012),(W+0x84,P),(W+0x74,D),(P+4,W),(P+8,O),(P+0x14,55),(P+0x18,1)]:
        c.write(addr,value)
    return c

def check():
    global rom,L,image,kind,base
    folder=OUT/sys.argv[1]
    receipt=json.loads((folder/'build.json').read_bytes())
    r,s=folder/'ssb64asm_extra.z64',folder/'symbols.log'
    assert digest(r)==receipt['sha256'] and inventory(PKG)==receipt['inputs']
    rom=CompiledRom(r);image=CssRom(r);L=symbols(s)
    base=L['Character.DRMUNDO_character_struct'];kind=image.fighter_id(base)
    assert kind==int(receipt['id'],16)
    for direction,name,als in [('nsp','DrMundoSpecials.throw_',0xe4),('dsp','DrMundoSpecials.dosage_',0xe6),('usp','DrMundoRecovery.',0xeb)]:
        for ga in ('ground','air'):
            assert image.word(L['Character.'+ga+'_'+direction+'.table']+4*kind)==L[name+ga+'_']
    assert image.word(L['Character.on_action_changed.table']+4*kind)==L['MundoHand.changed_']
    test_grip()
    if 'MundoFire.update_' in L:
        from check_fire import test_fire
        test_fire(globals())
    if 'MundoPulse.emit_' in L:
        from check_pulse import test_pulse
        test_pulse(globals())
    if 'quick' in sys.argv:return
    table=compiled_file_table(image)
    for name,off in [('main.bin',0),('character.bin',12),('bonesaw.bin',20)]:
        data=bytes(table[image.word(base+off)].extract('data'))
        assert data==(WORK/'build/extra_characters/DrMundo'/name).read_bytes(),name
        if off==12:
            from scripts.drmundo.native_recovery import triangles
            from scripts.blitz_humanoid.profile import target
            from hand import key
            a=json.loads((PKG/'source-manifest.json').read_bytes())['specials']
            assert target(data,15328+44*12+4)==a['hand']['armed']
            full=triangles(data,a['hand']['armed'])
            bare=triangles(data,a['hand']['empty'])
            weapon=set(map(key,a['blade']))
            assert len(full)==317 and len(bare)==213
            assert bare==[tri for tri in full if key(v for v,col in tri) not in weapon]
        if off==20:
            from scripts.drmundo.verify_classic_runtime import actual_constructor
            from scripts.drmundo.verify_animation_heap import NativeRom
            ctor=[actual_constructor(NativeRom(r),L,base,data,face) for face in (-1,1)]
            (folder/'cleaver.json').write_text(json.dumps(ctor,indent=2))
    files={k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(folder/'File.asm').read_text())}
    bindings=json.loads((PKG/'animation_sources.json').read_bytes())['bindings']
    if 'ground' in json.loads((PKG/'source-manifest.json').read_bytes()):
        from scripts.drmundo.ground.verify import verify_ground
        verify_ground(folder,PKG,image,L,files,kind,WORK/'build/extra_characters/DrMundo')
    if 'aerials' in json.loads((PKG/'source-manifest.json').read_bytes()):
        from scripts.drmundo.aerials.verify import verify_air
        verify_air(folder,PKG,image,L,files,kind,WORK/'build/extra_characters/DrMundo')
    if 'grapple' in json.loads((PKG/'source-manifest.json').read_bytes()):
        from scripts.drmundo.grapple.verify import verify_grabs
        verify_grabs(folder,PKG,image,L,files)
    for slot in bindings:
        fid=files['DRMUNDO_ANIM_'+slot]
        assert bytes(table[fid].extract('data'))==(PKG/'animations'/(slot+'.bin')).read_bytes(),slot
    for a,slot in [(228,'BONESAW_GROUND'),(229,'BONESAW_AIR'),(230,'DOSAGE_GROUND'),(231,'DOSAGE_AIR'),(235,'USP_GROUND'),(238,'USP_AIR')]:
        idx=image.word(L['Character.DRMUNDO_action_array']+(a-220)*20)>>22
        assert image.word(image.word(base+0x64)+idx*12)==files['DRMUNDO_ANIM_'+slot]
    motion={}
    if 'movement' in json.loads((PKG/'source-manifest.json').read_bytes()):
        from scripts.drmundo.movement.core import SLOTS,MIXED,read
        from scripts.blitz_humanoid.animation import decode_tracks
        bank=read(PKG/'native-bank-report.json')['routes']
        meta=read(PKG/'source-manifest.json')
        for slot,(action,duration,loop) in SLOTS.items():
            data=(PKG/'animations'/(slot+'.bin')).read_bytes()
            if slot in MIXED:
                from scripts.drmundo.movement.core import packed,evidence
                body=bytes.fromhex(meta['air_body_animation_hex'][slot])
                assert packed(slot,body,evidence(PKG))==data
                data=body
            tracks=decode_tracks(data,26)
            assert all(t.duration==duration and t.loop==loop for t in tracks.values()),slot
            for act in ([20,21] if action==20 else [action]):
                idx=image.word(0x80128dd8+20*act)>>22
                ptr=image.word(base+0x64)+idx*12
                command=bank[idx]['command'] if act<58 else L['DrMundoRecoveryData.'+slot.lower()]
                assert image.word(ptr)==files['DRMUNDO_ANIM_'+slot]
                assert image.word(ptr+4)==command and image.word(ptr+8)==1+MIXED.get(slot,0)
                if slot in ('FALL','FALL_AERIAL','FALL_SPECIAL'):
                    assert not image.word(0x80128dd8+20*act+4)
                motion[hex(act)]=dict(slot=slot,ticks=duration,loop=loop,index=idx)
        assert len(motion)==24
        (folder/'movement.json').write_text(json.dumps(motion,indent=2))
    print('All',len(bindings),'custom motion payloads,',len(motion),'movement routes, six inputs and three model files matched.')
    (folder/'boot.json').write_text(json.dumps(audit(r,s),indent=2))
    mem=verify(r,s)
    assert int(mem['fighter_id'],16)==kind and mem['all_motion_and_menu_bindings_accounted']
    (folder/'heap.json').write_text(json.dumps(mem,indent=2))
    print('Offline boot and allocation checks passed',mem['complete_motion_heap_bytes'])
    (folder/'checks.json').write_text(json.dumps(dict(sha256=digest(r),compiled=True,routes=6,clips=len(bindings),movement_routes=len(motion),
        hand=dict(triangles_removed=104,triangles_preserved=213,release=14,turn_ticks=18 if 'DrMundoSpecials.tilt' in L else None,rotation_ticks=280,swish='once per spawn'),
        fire=dict(lifetime=180,cost_ticks=list(range(0,180,20 if 'DrMundoSpecials.tilt' in L else 30)),rehit=30,damage=3,distinct_owners=2),
        recovery=dict(launch_cases=20,launch=7,active=[8,17],damage=[11,9,7],helpless=40),
        boundaries='Native CPU fixtures. Spawn, world contacts, match, graphics and hardware remain manual.'),indent=2))
if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    check()
