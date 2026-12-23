"""Verify the one-instruction repair independently of the local game snapshot."""
from repair import *
import check
import numpy as np
sys.path.insert(0,str(HERE.parents[2]/'tests'))
from test_scorpion_special_runtime import ScorpionRom
from test_achilles_signatures import AchillesMips,O,FP
from blitz_mips import STACK,symbols

def inspect(folder,bad):
    path=folder/'ssb64asm_extra.z64'
    receipt=read(folder/'build.json')
    assert receipt['sha256']==digest(path)
    im=ScorpionRom(path)
    labels=symbols(folder/'symbols.log')
    c=AchillesMips(im)
    c.map(O,bytes(0x2000))
    c.write(O+0x84,FP)
    c.write(FP+4,O)
    c.write(FP+8,int(receipt['id'],16))
    c.write(FP+0x24,0xa8)
    row=0x80128dd8+20*0xa8
    assert im.word(row+8)==0x80149fcc
    c.r[16],c.r[17],c.r[24]=row,FP,im.word(row+4)
    c.run(0x800e7a34,stop_at=0x800e7aa4)
    assert (c.read(FP+0x9d8),c.read(FP+0x9dc))==(0,0x80149fcc)
    c.r[5]=0xa8
    c.run(labels['AchillesGrabs.on_action_changed_'],a0=FP)
    # Dispatch through actual engine slots. Stop at the requested callback to
    # identify its phase without executing a second nested throw.
    hits=[]
    def record(cpu):
        assert cpu.r[4]==O
        hits.append([hex(cpu.pc),hex(cpu.r[31])])
    wait=labels['AchillesGrabs.wait_interrupt_']
    for key in (wait,0x80149fcc):c.traps[key]=record
    c.r[6]=FP
    c.write(STACK+0x20,O)
    c.run(0x800e19a8,stop_at=0x800e19c0)
    c.r[17]=FP
    c.write(STACK+0x90,O)
    c.run(0x800e6f78,stop_at=0x800e6f90)
    if bad:
        assert hits==[['0x80149fcc','0x800e19c0'],[hex(wait),'0x800e6f8c']],hits
    else:
        assert hits==[[hex(wait),'0x800e19c0']] and c.read(FP+0x9d8)==0,hits
    print(folder.name,hits,flush=True)
    return im.data,dict(sha256=receipt['sha256'],calls=hits)

def verify(folder):
    prior,old=inspect(PREVIOUS/'A09',True)
    candidate,new=inspect(folder,False)
    diff=np.flatnonzero(np.frombuffer(prior,dtype='u1')!=np.frombuffer(candidate,dtype='u1')).tolist()
    print('ROM byte changes',len(diff),list(map(hex,diff[:18])),flush=True)
    offset=ScorpionRom.offset(0x8059fb70)+3
    assert prior[offset]==0xd8 and candidate[offset]==0xdc
    assert [d for d in diff if not 0x10<=d<0x18]==[offset]
    save(folder/'dispatch.json',dict(A09=old,A10=new,changed_offsets=[hex(d) for d in diff]))
    if 'full' in sys.argv:check.verify(folder)

if __name__=='__main__':verify(OUT/sys.argv[1])
