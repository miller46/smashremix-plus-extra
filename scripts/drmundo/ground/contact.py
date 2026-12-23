"""Compare each native strike against the fitted skin, including the secondary dash box.
The joint matrix cache is supplied from the decoded mesh. Point transformation,
victim registration, command parsing and the grip hook come from M06's ROM.
"""
from native import *
import numpy as np

actor=read(d/'actor.json')
points=np.array(actor['v'])
blade=points[[i for tri in actor['tris'] if tri[-1] for i in tri[:3]],1:]
assert len(blade)==312
parts={12:blade,6:points[points[:,0]==6,1:],10:points[points[:,0]==10,1:]}
dash=setup(MundoDashCompiledTests(),DashRom(rom))
dash.size=struct.unpack_from('>f',(PKG/'main.bin').read_bytes(),image.word(L['Character.DRMUNDO_character_struct']+0x60))[0]
rows=[]
for side in (1,-1):
    c=dash.fixture(side,1.)
    assert abs(c.actual_top_scale[0]-1.05)<.00001
    c.traps[0x800eabdc]=lambda cpu:cpu.r.__setitem__(2,0)
    c.map(L['ChargeSmashAttacks.charged_smash_fighter_array'],bytes(32))
    c.map(0x800466fc,bytes(16))
    model=0x80700000
    c.map(image.word(L['Character.DRMUNDO_character_struct']+0x34),struct.pack('>I',model))
    hand=c.read(FP+0x928)
    c.write(hand+4,O)
    for slot,row in g['actions'].items():
        c.write(hand+0x50,model+info['specials']['hand']['empty'])
        c.r[5]=row['action']
        c.run(L['MundoHand.changed_'],a0=FP)
        assert c.read(hand+0x50)==model+info['specials']['hand']['armed']
        c.float_at(O+0x78,0)
        f.begin(c,row['action'])
        for t in range(1,row['marks']['END']+1):
            step(c,t)
            for i in (0,1):
                addr=FP+0x294+0xc4*i
                if not c.read(addr):continue
                part=c.read(addr+8)-4
                node=c.read(addr+0x14)
                assert node==c.read(FP+0x8e8+(part+4)*4)
                cache=0x81012000+i*0x100
                c.write(node+4,O);c.write(node+0x84,cache);c.write(cache+5,1,1)
                mat=np.eye(4)
                mat[:3]=np.array([[0,0,side],[0,1,0],[-side,0,0]])@np.array(actor['motion']['new'+slot][t][part])
                for j in range(4):
                    for k in range(4):c.float_at(cache+0x50+(k*4+j)*4,float(mat[j,k]))
                for j in range(3):c.write(addr+0x44+j*4,c.read(addr+0x18+j*4))
                c.r[5]=addr+0x44;c.run(0x800edf24,a0=node)
                center=np.array([c.float_at(addr+0x44+j*4) for j in range(3)])
                skin=parts[part]@mat[:3,:3].T+mat[:3,3]
                margin=c.float_at(addr+0x24)-np.linalg.norm(skin-center,axis=1).max()
                assert margin>=0,(slot,t,part,margin)
                rows.append([side,slot,t,part,center.tolist(),float(margin)])
            if slot=='DASH_ATTACK' and t==9:
                victim=0x8100e000
                for _ in range(2):
                    c.r[4:8]=[FP,0,victim,0]
                    c.write(c.r[29]+16,0);c.write(c.r[29]+20,0)
                    c.run(0x800e26bc)
                for j in (0,1):
                    record=FP+0x294+0xc4*j+0x5c
                    assert [c.read(record+i*8) for i in range(4)]==[victim,0,0,0]
                    assert c.read(record+4)&0x80000000
levels={}
for s in ['FTILT','FSMASH']:
    levels[s]=[float(np.mean([v[4][1] for v in rows if v[1]==s+suffix])) for suffix in
        ('_HIGH','_MID_HIGH','','_MID_LOW','_LOW')]
    assert (np.diff(levels[s])<-20).all()
for side,slot,t,part,center,margin in rows:
    if slot=='DSMASH':assert (center[0]*side>0)==(part==12)
print(len(rows),'active box samples. Minimum margin',round(min(r[-1] for r in rows),2),levels)
save(d/'contacts.json',dict(sha256=g['sha256'],checks=rows,heights=levels,
    restored_grip=34,dash_shared_records=2,minimum_margin=min(r[-1] for r in rows)))
