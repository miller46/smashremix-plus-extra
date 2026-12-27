"""Actual ROM checks. Engine constructors and status changes are explicit test doubles."""
import os
import re
import sys
import json
import struct
from unittest.mock import patch
from types import SimpleNamespace
from source import ROOT, NAME, WORK, sha, write
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human'),str(ROOT/'tests'),str(ROOT/'scripts')]
from tests.blitz_mips import symbols, Mips, float_word
from tests.css_native_files import compiled_file_table
from tests.test_css_preview_runtime import CssRom
from scripts.blitz.boot_check import audit
from scripts.audit_grab_wait import Capture, probe
from scripts.scorpion import verify_motion_heap as heap
from scripts.base_human.throws import test_release

read=lambda p:json.loads(p.read_bytes())


def costumes(rom,labels,out):
    from scripts.blitz_humanoid.profile import chain,target
    model=read(out/'model.json')
    pkg=out/'package'
    packed=(out/'candidate/character.bin').read_bytes()
    main=(out/'candidate/main.bin').read_bytes()
    table=model['suit_table']
    assert target(main,chain(main,0)[-2])==table
    assert packed[table:table+4]==b'JIM4'
    assert len(set(d['2'] for d in model['suits']))==4
    assert len({sha(pkg/f'stock_icon_{i}.png') for i in range(4)})==4
    # Emulate independent fighter allocations with the same relocated character file.
    c=Mips(rom)
    base=0x80200000
    c.map(base,packed)
    for addr in chain(packed,4):c.write(base+addr,base+target(packed,addr))
    ports=[0x81000000,0x81008000]
    for p in ports:
        c.map(p,bytes(0x8000))
        c.write(p+0x9C8,p+0x1000)
        c.write(p+0x1348,base+table)
        for key in model['suits'][0]:
            j=int(key)
            c.write(p+0x8e8+(j+4)*4,p+0x2000+256*j)
    for i in range(4):
        for p,k in zip(ports,(i,3-i)):
            c.write(p+16,k,1)
            c.run(labels['JimSuits.update_'],a0=p)
        for p,k in zip(ports,(i,3-i)):
            for key,d in model['suits'][k].items():
                assert c.read(p+0x2050+256*int(key))==base+d
    return 8


def specials(rom,labels):
    def label(key):return labels[NAME+'.JimB.'+key]
    o,fp,wp,wo=0x81000000,0x81001000,0x81003000,0x81004000
    results=[]
    for facing in (-1,1):
        for move,ids in [('gun',[228,229]),('whip',[230,231]),('spin',[235,238])]:
            for air,action in enumerate(ids):
                for hold in ([0,1,2,3] if move=='gun' else [0]):
                    c=Mips(rom)
                    c.map(o,bytes(0x7000))
                    c.write(o+0x84,fp)
                    c.write(fp+0x930,o+0x5000)
                    c.write(fp+0x9C8,o+0x6000)
                    c.write(o+0x6064,2)
                    if NAME+'.JimB.bolt_file' in labels:
                        c.map(label('bolt_file'),bytes(4))
                        c.write(o+0x634c,0 if hold==3 else 0x80200000)
                    c.write(fp+0x14C,air)
                    c.write(fp+0x1C2,80*facing,1)
                    c.write(wo+0x84,wp)
                    c.write(wo+0x74,wo+0x100)
                    c.write(wp+0x18,facing)
                    shots,exits=[],[]
                    def change(m):
                        assert m.r[4]==o and m.r[5] in (action,59)
                        m.write(fp+0x24,m.r[5])
                        m.write(o+0x78,m.r[6])
                    def launch(m):
                        assert m.r[4]==o and m.r[5]==label('bolt') and m.r[17]==fp
                        if NAME+'.JimB.bolt_file' in labels:
                            assert m.read(label('bolt_file'))==0x80200000
                        shots.append(t)
                        m.r[2]=0 if hold==2 else wo
                    def muzzle(m):
                        assert m.r[4]==o+0x5000
                        assert [m.float_at(m.r[5]+i) for i in (0,4,8)]==[-49.,-172.,49.]
                    def helpless(m):
                        assert m.r[5]==float_word(.75) and m.read(m.r[29]+20)==float_word(1)
                        exits.append('helpless')
                    c.traps.update({0x800E6F24:change,0x800EDF24:muzzle,0x801655C8:launch,0x800269C0:lambda m:None,
                        0x800DEEC8:lambda m:m.write(fp+0x14C,1),0x800DEE98:lambda m:m.write(fp+0x14C,0),
                        0x800DEE54:lambda m:exits.append('default'),0x801438F0:helpless,
                        0x800D8BB4:lambda m:None,0x800D90E0:lambda m:None})
                    c.run(label(move+('_a_' if air else '_g_')),a0=o)
                    assert c.read(fp+0x24)==action
                    lifts=[]
                    for t in range(76):
                        if t:c.float_at(o+0x78,c.float_at(o+0x78)+1)
                        c.write(fp+0x1BC,0x4000 if hold and t<29 else 0,2)
                        c.run(label('main_'),a0=o)
                        if exits:break
                        c.float_at(fp+0x4C,0)
                        c.run(label('physics_'),a0=o)
                        if c.float_at(fp+0x4C):
                            lifts.append((t,c.float_at(fp+0x48),c.float_at(fp+0x4C)))
                        if t==9 and move!='spin':
                            c.run(label('land_' if air else 'depart_'),a0=o)
                            assert c.read(fp+0x14C)==1-air
                    if move=='gun':
                        assert shots==([] if hold==3 else [6,13,20,27] if hold else [6]),shots
                        assert t==(39 if hold else 18)
                        if hold<2:
                            assert c.float_at(wp+32)==144*facing and c.read(wp+0x268)==16
                            c.run(label('hit_'),a0=wo)
                            assert c.r[2]==1
                    elif move=='spin':
                        assert lifts==[(i,30*facing,36) for i in range(6,34)],lifts
                        assert t==42 and c.read(fp+0x148,1)==2
                        c.run(label('land_spin_'),a0=o)
                        assert c.read(fp+0x24)==59 and c.read(fp+0x14C)==0
                    else:assert t==40
                    assert exits==['helpless' if move=='spin' else 'default']
                    results.append(dict(action=action,facing=facing,held=bool(hold),pool_full=hold==2,missing_file=hold==3,
                        emissions=shots,lift_ticks=len(lifts),exit=t,status=exits[0]))
    return results


def check(out):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    dest=out/'candidate'
    info=read(dest/'build.json')
    pkg=out/'package'
    sym=dest/'logfile.log'
    path=dest/info['rom']
    assert sha(path)==info['sha256'] and sha(sym)==info['symbols'] and sha(pkg/'manifest.json')==info['package']
    for file,h in read(pkg/'manifest.json')['files'].items():
        assert sha(pkg/file)==h,file
    write(dest/'boot.json',audit(path,sym))
    rom=CssRom(path)
    labels=symbols(sym)
    table=compiled_file_table(rom)
    def constants(path):
        return {k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',path.read_text())}
    files=constants(dest/'File.asm')
    common=constants(ROOT/'smashremix/src/Action.asm')
    fighter=int(info['id'],16)
    key=NAME.upper()
    base=labels['Character.'+key+'_character_struct']
    assert rom.fighter_id(base)==fighter
    assert rom.word(labels['CharacterSelect.selection_action_table']+fighter*4)==0x10004
    for f,off in [('main.bin',0),('character.bin',12)]:
        blob=bytes(table[rom.word(base+off)].extract('data'))
        assert blob==(dest/f).read_bytes(),f
    clips=read(pkg/'animation_sources.json')
    for slot,entry in clips.items():
        b=bytes(table[files[key+'_ANIM_'+slot]].extract('data'))
        assert b==(pkg/'animations'/(slot+'.bin')).read_bytes(),slot
    matches=[]
    pattern=r'Character.edit_(menu_)?action_parameters\('+key+r',\s*([\w.]+),\s*File\.'+key+r'_ANIM_(\w+),\s*([^,]+),\s*(0x\w+)\)'
    for file in pkg.glob('*.asm'):
        for menu,token,slot,command,flag in re.findall(pattern,file.read_text()):
            action=common[token[7:]] if token.startswith('Action.') else int(token,0)
            if menu:row=rom.word(base+0x68)+12*action
            else:
                record=(0x80128DD8+20*action if action<0xdc else
                        labels['Character.'+key+'_action_array']+20*(action-0xdc))
                row=rom.word(base+0x64)+12*(rom.word(record)>>22)
                if slot.startswith(('NSP_','USP_','DSP_')):
                    for off,callback in [(4,'main_'),(12,'physics_'),(16,'map_')]:
                        assert rom.word(record+off)==labels[NAME+'.JimB.'+callback],(token,off)
            assert rom.word(row)==files[key+'_ANIM_'+slot],slot
            assert rom.word(row+8)==int(flag,16),slot
            if command!='-1':
                assert rom.word(row+4)==labels[NAME+'.'+command],command
            matches.append([token,slot,hex(row)])
    assert set(clips)=={m[1] for m in matches},set(clips)-{m[1] for m in matches}
    write(dest/'routes.json',matches)
    print(len(clips),'clips',len(matches),'routes',flush=True)
    result=dict(rom=info,clips=len(clips),routes=len(matches))
    if (pkg/'colors.json').exists():
        result['costume_cases']=costumes(rom,labels,out)
        from scripts.jim.study import sheets
        sheets(out)
    from scripts.jim.contacts import check as contacts
    contacts(out,rom,labels,table,fighter)
    if 'NSP_GROUND' in clips:
        for key,move in [('nsp','gun'),('dsp','whip'),('usp','spin')]:
            for where in ['ground','air']:
                address=labels['Character.'+where+'_'+key+'.table']+4*fighter
                assert rom.word(address)==labels[NAME+'.JimB.'+move+'_'+where[0]+'_']
        ray=table[rom.word(base+0x14)]
        assert ray.tbl==0 and bytes(ray.extract('data'))==(pkg/'bolt.bin').read_bytes()
        from scripts.blitz_humanoid.profile import chain,target
        main=table[rom.word(base)]
        payload=bytes(main.extract('data'))
        fields=chain(payload,0)
        idx=[v[0] for v in struct.iter_unpack('>H',main.idx)]
        ptr=rom.word(base+0x60)+0x34c
        assert idx[fields.index(ptr)]==rom.word(base+0x14) and target(payload,ptr)==0
        assert rom.word(labels[NAME+'.JimB.bolt']+8)==labels[NAME+'.JimB.bolt_file']
        checks=specials(rom,labels)
        write(dest/'specials.json',checks)
        result['special_cases']=len(checks)
        print(len(checks),'special cases',flush=True)
    hold=probe(Capture(path,rom.source),labels,fighter)
    assert not hold['recursive'] and hold['exit']=='0x0'
    assert int(hold['input'],16)==labels[NAME+'.'+NAME+'Grabs.wait_interrupt_']
    result['hold']=hold
    for paired in [False,True]:
        import paired_view
        from scripts.jim.pair import pairs
        with patch.object(paired_view,'pairs',pairs):
            values=test_release(path,labels,table,{NAME:read(pkg/'person.json')},read(pkg/'profile.json'),
                                paired=paired,preview=(out,dest) if paired else None)
        result['attachment' if paired else 'release']=values
    subject=dict(labels,**{'Character.SCORPION_character_struct':base})
    with patch.object(heap,'symbols',return_value=subject),patch.object(heap,'SSBtbl',SimpleNamespace(fromROM=lambda _:table)):
        memory=heap.verify(path,sym)
    assert int(memory['fighter_id'],16)==fighter
    result['allocation']=memory['complete_motion_heap_bytes']
    write(dest/'verification.json',result)
    print('Verified',info['version'],result['allocation'],flush=True)


if __name__=='__main__':
    check(WORK/sys.argv[1])
