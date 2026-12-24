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
