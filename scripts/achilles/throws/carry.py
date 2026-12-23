"""Load all 26 tracks, including the native hidden-child selection."""
from partner import *
from scripts.blitz_humanoid.animation import unpack_pose,decode_tracks
folder=OUT/sys.argv[1]
player=reader(folder)
proof={}
for s in ('GRAB','GRAB_PULL','THROW_F','THROW_B'):
    c=player.fixture()
    allocate=c.traps[0x800092D0]
    def link(cpu):
        allocate(cpu)
        cpu.write(N.HNODE+0x6c,N.AOBJS+25*10*0x24)
    c.traps[0x800092D0]=link
    player.load(c,s,action=ROUTES[s])
    assert c.read(N.FP+0x95c)==N.HNODE and c.read(N.HNODE+0x14)==N.NODES
    tracks=decode_tracks((DEST/'animations'/(s+'.bin')).read_bytes(),26)
    n=META[s][0]
    worst=0
    for t in range(n+1):
        if t:player.advance(c)
        for j in range(26):
            node=N.NODES+256*j if j<25 else N.HNODE
            for offset,x in zip(N.TRS,unpack_pose(tracks[j].sample(t))):
                err=abs(c.float_at(node+offset)-x)
                worst=max(worst,err)
                assert err<.002,(s,t,j,offset,x,c.float_at(node+offset))
    proof[s]=dict(ticks=n,tracks=26,error=worst)
    print(s,proof[s],flush=True)
check.write(folder/'carry.json',proof)
