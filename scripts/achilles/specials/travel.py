"""Sample clear-air motion on real compiled launch and physics routines without a stage."""
from actions import *
from setup_pass import OUT,DEST,PARENT,A02
import check
sys.path.insert(0,str(ROOT/'tests'))
from test_achilles_recovery import AchillesRecoveryCompiledTests
from test_achilles_signatures import AchillesRom,O,FP,ATTR,symbols

def fly(folder,package,stick,lr):
    r=AchillesRecoveryCompiledTests()
    r.rom=AchillesRom(folder/'ssb64asm_extra.z64')
    r.labels=symbols(folder/'symbols.log')
    r.own_id=r.rom.fighter_id(r.labels['Character.ACHILLES_character_struct'])
    r.package=package
    c=r.fixture()
    c.traps.pop(0x800D90E0)
    c.write(FP+0x1c2,lr*stick&255,1)
    c.write(FP+0x44,lr&0xffffffff)
    c.write(FP+0x14c,1)
    c.run(r.label('air_'),a0=O)
    points=[]
    x=y=0
    for t in range(1,38):
        c.float_at(O+0x78,t)
        c.run(r.label('main_'),a0=O)
        if c.read(FP+0x17c):
            c.run(r.label('physics_'),a0=O)
            x+=lr*c.float_at(FP+0x48)
            y+=c.float_at(FP+0x4c)
        points.append([round(x,3),round(y,3)])
    return points
if __name__=='__main__':
    current=OUT/sys.argv[1]
    data={}
    for name,stick in [('A02',0),('vertical',-60),('normal',0),('long',60)]:
        f,p=(A02/'A02',PARENT) if name=='A02' else (current,DEST)
        points=fly(f,p,stick,1)
        assert points==fly(f,p,stick,-1)
        print(name,'height',max(y for x,y in points),'travel by tick 37',points[-1])
        data[name]=points
    assert data['normal'][-1][1]>data['A02'][-1][1]
    assert data['long'][-1][0]>data['normal'][-1][0]>data['vertical'][-1][0]
    check.write(current/'flight.json',data)
