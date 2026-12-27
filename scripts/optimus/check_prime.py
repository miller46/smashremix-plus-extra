"""Inspect the scoped ROM and execute the compiled hold/release and panel paths."""
from pathlib import Path
import sys,os,json,struct,re,inspect
from types import SimpleNamespace
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human'),str(ROOT/'scripts'),str(ROOT/'tests')]
from build import sha,write
from check import symbols,compiled_file_table,CssRom,probe,Capture,audit,heap
import throws
from tests.blitz_mips import Mips
from scripts.blitz_humanoid.profile import chain
from scripts.scorpion.source_contract import display_triangles

def read(p):return json.loads(p.read_bytes())
def verify(out):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    p=out/'fighters/Optimus'
    d=out/'candidate'
    receipt=read(d/'build.json')
    path=d/'ssb64asm_extra.z64'
    sym=d/'symbols.log'
    assert sha(path)==receipt['rom_sha256'] and sha(sym)==receipt['symbols_sha256']
    assert sha(p/'manifest.json')==receipt['manifest']
    for k,v in read(p/'manifest.json')['files'].items():assert sha(p/k)==v,k
    layout=read(d/'sram-layout.json')
    assert layout['profile']=='legacy32' and layout['identity_subject']['ordered_extra_roster']==['Optimus']
    rom=CssRom(path)
    labels=symbols(sym)
    table=compiled_file_table(rom)
    def constants(file):
        return {k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',file.read_text())}
    files=constants(d/'File.asm')
    common=constants(ROOT/'smashremix/src/Action.asm')
    fighter=int(receipt['packages']['OPTIMUS'],16)
    base=labels['Character.OPTIMUS_character_struct']
    assert rom.fighter_id(base)==fighter
    assert rom.word(labels['CharacterSelect.selection_action_table']+fighter*4)==0x10004
    main,body=[bytes(table[rom.word(base+i)].extract('data')) for i in [0,12]]
    # The appender rewrites the stock palette and native relocation chain.
    assert body==(d/'character.bin').read_bytes()
    assert main==(d/'main.bin').read_bytes()
    assert len(chain(main,356)) and len(chain(body,4))
    attrs=rom.word(base+0x60)
    assert abs(struct.unpack_from('>f',main,attrs)[0]-1.11)<1e-4
    clips=read(p/'animation_sources.json')
    for slot,binding in clips.items():
        fid=files['OPTIMUS_ANIM_'+slot]
        assert bytes(table[fid].extract('data'))==(p/'animations'/(slot+'.bin')).read_bytes()
    matches=[]
    pattern=(r'Character.edit_(menu_)?action_parameters\(OPTIMUS,'
             r'\s*([\w.]+),\s*File\.OPTIMUS_ANIM_(\w+),\s*([^,]+),\s*(0x\w+)\)')
    for asm in p.glob('*.asm'):
        for menu,token,slot,command,flag in re.findall(pattern,asm.read_text()):
            action=common[token[7:]] if token.startswith('Action.') else int(token,0)
            if menu:row=rom.word(base+0x68)+12*action
            else:
                record=0x80128DD8+20*action if action<0xdc else labels['Character.OPTIMUS_action_array']+20*(action-0xdc)
                index=rom.word(record)>>22
                row=rom.word(base+0x64)+12*index
                if slot in ('FOLD','DRIVE','RAM','UNFOLD','BOOST','AXE'):
                    for offset,key in [(4,'main_'),(12,'physics_'),(16,'map_')]:
                        assert rom.word(record+offset)==labels['Prime.'+key],(slot,key)
            assert rom.word(row)==files['OPTIMUS_ANIM_'+slot],(token,slot,hex(row),hex(rom.word(row)))
            assert rom.word(row+8)==int(flag,16),(slot,flag)
            if command!='-1':
                candidates=[v for k,v in labels.items() if k.endswith('.'+command) or k==command]
                assert candidates==[rom.word(row+4)],(command,candidates,hex(rom.word(row+4)))
            matches.append([token,slot,hex(row)])
    assert set(clips)=={m[1] for m in matches},set(clips)-{m[1] for m in matches}
    print(len(clips),'clips',len(matches),'compiled routes',flush=True)
    write(d/'routes.json',matches)
    if 'FOLD' in clips:
        from gearbox import test
        write(d/'gearbox.json',test(rom,labels))
        panel_checks(p,d,rom,labels,main,attrs,body)
        contact_checks(d,rom,labels)
    hold=probe(Capture(path,rom.source),labels,fighter)
    assert not hold['recursive'] and hold['exit']=='0x0'
    for case,requests in hold['cases'].items():
        assert len(requests)==1 and int(requests[0][0],16)==(170 if case.endswith('back') else 169)
    people={'Optimus':dict(scale=1.11)}
    profile=read(p/'profile.json')
    # The Base Human fixture hardcodes its original 8 / 9. Use the new
    # specified throw damage while keeping every timing and cleanup check.
    src=inspect.getsource(throws.exercise)
    if 'FOLD' in clips:src=src.replace('18,9)','18,12)').replace('16,8)','16,10)')
    env=dict(vars(throws))
    exec(src,env)
    with patch.object(throws,'exercise',env['exercise']):
        release=throws.test_release(path,labels,table,people,profile)
    write(d/'grabs.json',dict(hold=hold,release=release,attach=throws.test_release(path,labels,table,people,profile,paired=True)))
    print(len(release),'throw routes',flush=True)
    subject=dict(labels,**{'Character.SCORPION_character_struct':base})
    with patch.object(heap,'symbols',return_value=subject),patch.object(heap,'SSBtbl',SimpleNamespace(fromROM=lambda _:table)):
        memory=heap.verify(path,sym)
    assert int(memory['fighter_id'],16)==fighter
    write(d/'memory.json',memory)
    print('motion heap',memory['complete_motion_heap_bytes'])
    write(d/'boot.json',audit(path,sym))
    # Run the same movement and geometry assertions on the staged export
    # before committing time to paired match replays.
    import unittest
    from tests import test_optimus as regression
    with patch.object(regression,'PACKAGE',p):
        suite=unittest.defaultTestLoader.loadTestsFromModule(regression)
        if not unittest.TextTestRunner().run(suite).wasSuccessful():
            raise AssertionError('Matched Optimus package failed regression checks')

def contact_checks(d,rom,labels):
    # Decode the assembled smash stream independently of the source markers.
    start=labels['Optimus.OptimusCombatData.dsmash']
    word=lambda n:rom.word(start+4*n)
    assert [word(n) for n in (0,1,3,28,29,30)]==[0x18000000,0x04000009,0x04000006,
                                                    0x04000005,0x18000000,0]
    assert (word(5),word(9))==(0x98503400,0x98803400)
    boxes=[]
    for i in range(3):
        off=start+52+i*20
        code,size,x,y,z,angle=struct.unpack('>IHhhhH',rom.block(off,14))
        assert code>>26==3 and (code>>23)&7==i
        boxes.append([code>>13&0xff,code>>5&0xff,x,y,z,size//2,angle>>6])
    assert boxes==[[10,16,46,0,0,137,38],[16,16,46,0,0,137,142],[5,14,0,-87,0,143,68]]
    descriptors={}
    for key,values in [('f',[52,10,39,95,0,70,0]),('b',[52,12,38,100,0,74,0])]:
        addr=labels['Optimus.OptimusGrabsData.throw_'+key+'_descriptor']
        row=list(struct.unpack('>14i',rom.block(addr,56)))
        assert row==values+[-1,0,361,0,0,20,0]
        descriptors[key]=row
    write(d/'contact.json',dict(hit_on=15,hit_off=20,slam=boxes,throw=descriptors))

def panel_checks(p,d,rom,labels,main,attrs,body):
    r=read(p/'displays.json')
    modes=r['displays']
    anchor=struct.unpack_from('>H',main,attrs-0x42c+2)[0]*4
    assert anchor in modes['Robot'].values()
    q=Mips(rom)
    fp,obj,attr,model=0x81002000,0x81001000,0x81005000,0x80200000
    q.map(0x81000000,bytes(0x10000))
    q.write(fp+4,obj)
    q.write(fp+0x9c8,attr)
    q.write(attr-0x42c,model+anchor)
    for k in modes['Robot']:q.write(fp+0x8e8+(int(k)+4)*4,0x81007000+int(k)*256)
    views=[]
    for c,paint in enumerate(r['paints']):
        q.write(fp+0x10,c,1)
        for action,t,view in [(10,0,'Robot'),(0xe6,10,'Robot'),(0xe6,11,'Truck'),(0xe7,0,'Truck'),
            (0xe8,6,'Truck'),(0xe9,5,'Truck'),(0xe9,6,'Robot'),(0xbd,9,'Robot'),(0xbd,10,'Approval'),
            (0xbd,49,'Approval'),(0xbd,50,'Robot'),(0xe4,5,'Energon'),(0xe4,28,'Robot'),(0xe7,12,'Truck'),(0x34,2,'Robot'),
            (0xeb,6,'Robot'),(0xeb,7,'Ignition'),(0xeb,9,'Ignition'),(0xeb,10,'Jets'),
            (0xeb,18,'Jets'),(0xeb,19,'Ignition'),(0xeb,22,'Ignition'),(0xeb,23,'Robot'),
            (0xeb,12,'Jets'),(0x3b,0,'Robot'),(0xeb,11,'Jets'),(0x34,0,'Robot')]:
            q.write(fp+0x24,action)
            q.float_at(obj+0x78,t)
            q.run(labels['PrimeLook.update_'],a0=fp)
            for k,default in modes['Robot'].items():
                expected=paint.get(k,default)
                if view=='Truck':
                    expected=paint.get('Truck',modes['Truck']['1']) if k=='1' else r['empty']
                elif view!='Robot' and k in modes[view]:expected=modes[view][k]
                actual=q.read(0x81007000+int(k)*256+0x50)-model
                assert actual==expected,(c,action,t,k,actual,expected)
                assert bool(display_triangles(body,actual))==(expected!=r['empty'])
            views.append([c,action,t,view])
    print(len(views),'compiled panel checks')
    write(d/'panels.json',views)
if __name__=='__main__':verify(ROOT/'artifacts/optimus'/sys.argv[1])
