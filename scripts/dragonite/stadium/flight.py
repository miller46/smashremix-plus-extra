"""Exercise the actual common fresh-input check and aerial jump with installed stats."""
from check import *
from tests.blitz_mips import signed
lease()
d=OUT/sys.argv[1]
rom=CompiledRom(next(d.glob('*.z64')))
l=symbols(d/'logfile.log')
base=l['Character.DRAGONITE_character_struct']
fighter=rom.fighter_id(base)
attrs=rom.word(base+0x60)
b=(OUT/'workspace/build/extra_characters/Dragonite/main.bin').read_bytes()
results=[]
for used in range(1,7):
    for age in [0,10]:
        for stick in [-60,60]:
            c=Mips(rom);c.map(O,bytes(0x10000))
            for a,v in [(O+0x84,F),(F+4,O),(F+8,fighter),(F+0x44,1),(F+0x9c8,ATTR),(F+0x14c,1),(F+0x24,26),(O+0x74,TOP),(F+0x8e8,TOP)]:
                c.write(a,v)
            for i in range(0,0xc0,4):c.write(ATTR+i,struct.unpack_from('>I',b,attrs+i)[0])
            assert c.read(ATTR+0x64)==6
            c.write(F+0x148,used,1); c.write(F+0x269,age,1)
            c.write(F+0x1c2,stick&255,1);c.write(F+0x1c3,80,1)
            status=[]
            def change(cpu):
                assert cpu.r[4]==O
                status.append(cpu.r[5]);cpu.write(F+0x24,cpu.r[5])
            c.traps[0x800E6F24]=change
            c.traps[0x800F3794]=lambda cpu:cpu.r.__setitem__(2,0)
            c.traps[0x8013FA90]=lambda cpu:None
            c.traps[l['FootStool.foot_stool_check_']]=lambda cpu:cpu.r.__setitem__(2,0)
            c.run(0x8014019c,a0=O,limit=30000)
            row=(used,age,stick,c.read(F+0x148,1),status,c.float_at(F+0x4c))
            accept=used<6 and age==0
            assert row[3]==used+int(accept) and status==([25 if stick<0 else 24] if accept else [])
            assert (row[-1]>0)==accept,row
            results.append(row)
write(d/'flight.json',results)

# Native jump flags select the parent tree at runtime. A correct-looking
# body alone cannot detect an inherited somersault above the pelvis.
image=CssRom(next(d.glob('*.z64')))
files=compiled_file_table(image)
meta=read(PKG/'animation_sources.json')['bindings']
review={}
for action,slot in enumerate(('JUMP_F','JUMP_B','AIR_JUMP_F','AIR_JUMP_B'),22):
    motion=image.word(0x80128DD8+action*20)>>22
    param=image.word(base+0x64)+motion*12
    flag=image.word(param+8)
    assert flag==1 and not meta[slot]['hidden_prefix'],(slot,flag)
    assert bytes(files[image.word(param)].extract('data'))==(PKG/'animations'/(slot+'.bin')).read_bytes()
    w=decode(slot)
    height=w[:,8,1,3]-w[:,1,1,3]
    assert min(height)>290
    review[slot]=dict(flags=flag,samples=len(w),least_head_clearance=float(min(height)))
write(d/'orientation.json',review)
print('Four unprefixed upright jump bindings passed',sum(r['samples'] for r in review.values()),'frames')
