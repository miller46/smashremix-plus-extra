"""Mundo's own emergency medicine. Shared descent and planted reset."""
import math

def hang(ctx,t):
    s=math.sin(t*math.pi/12)
    b=math.sin(t*math.pi/12+.65)
    ctx['body'](.007,0,.155+.05*b,-.18,.24-.10*s,-.12,.04*b)
    ctx['arm']('L',(.72,-.87-.08*b,1.92+.34*s),(1,.20,-.35),-.50+.41*b)
    ctx['arm']('R',(-.85,.72,1.48-.22*s),(-1,.18,-.26),1.72-.29*b)
    ctx['legs'](True,.73+.18*s,-.84+.18*b,.30)

def fall(ctx,t,air):
    hang(ctx,t)
    return 1

def rise(ctx,t,air):
    if t==40:
        hang(ctx,0)
        return 1
    e,path=ctx['ease'],ctx['path']
    load=e(t,(0,0),(5,1),(7,.34),(9,0))
    reach=e(t,(6,0),(10,1),(16,1),(26,0))
    panic=e(t,(17,0),(27,1),(40,1))
    w=e(t,(0,0),(4,1))
    ctx['body'](.10*load+.007*panic,.066*load,.41*load-.18*reach+.255*panic,
        .24*load-.57*reach-.18*panic,.39*load-.46*reach+.24*panic,.12*load-.15*reach-.12*panic,-.155*reach+.032*panic)
    # Left palm checks the heart and then leads, right hand sweeps well back.
    l=path(t,'L',(3,(.98,-.47,1.66)),(6,(.03,-.66,1.32)),(7,(.08,-.70,1.46)),
        (10,(.39,-.69,2.37)),(15,(.44,-.63,2.40)),(22,(.87,-.38,2.02)),
        (28,(1.18,-.52,1.31)),(34,(.94,-.83,1.59)),(40,(.72,-.94,1.92)))
    r=path(t,'R',(5,(-.99,.08,.95)),(10,(-.84,.66,.89)),(17,(-.84,.84,1.15)),
        (24,(-.99,.53,1.54)),(30,(-1.12,.13,1.78)),(35,(-.93,.50,1.68)),(40,(-.85,.72,1.48)))
    ctx['arm']('L',l,(1,.2,-.35),e(t,(0,0),(6,-.62),(12,-1.30),(22,-1.0),(30,.13),(40,-.33)))
    ctx['arm']('R',r,(-1,.18,-.26),e(t,(0,0),(6,.2),(12,1.03),(20,1.14),(30,.67),(40,1.49)))
    ctx['legs'](air or t>=7,e(t,(0,0),(6,.58 if air else 0),(11,-.22),(17,-.43),(26,1.20),(40,.73)),
        e(t,(0,0),(6,-.18 if air else 0),(12,-.87),(19,-.73),(25,.38),(34,-1.02),(40,-.73)),
        e(t,(0,0),(10,.18),(28,.38),(40,.30)))
    return w

def land(ctx,t,air):
    e,path=ctx['ease'],ctx['path']
    load=e(t,(0,0),(4,1),(10,.27),(15,.33),(22,0))
    air=e(t,(0,1),(5,0))
    ctx['body'](.106*load,.064*load,.44*load+.185*air,-.18+.30*load,.34*load+.24*air,.05*load-.12*air)
    # Reach both boots to the floor on contact. Absorb at hip, then lift chin.
    ctx['legs'](False)
    ctx['arm']('L',path(t+1,'L',(1,(.72,-.94,1.92)),(6,(.85,-.67,.65)),(12,(1,-.18,.84)),(23,ctx['rest']['hand.L'])),
        (1,.2,-.35),-.33+.6*load)
    ctx['arm']('R',path(t+1,'R',(1,(-.85,.72,1.48)),(6,(-.86,.23,.67)),(13,(-1,-.05,.85)),(23,ctx['rest']['hand.R'])),
        (-1,.18,-.26),.48-load*.41+1.01*air)
    return e(t,(0,1),(13,1),(22,0))
