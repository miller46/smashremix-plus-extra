"""Six immutable heads, one vertex set. Change only green pixels of the three RGBA16 maps."""
import struct,hashlib
from scripts.blitz_humanoid.profile import chain,target
COLORS=['Green','Red','Blue','Gold','Pink','Platinum']
# RODCLR 2, 6, 1, 8, 5 and 7 in the supplied reference set, reduced to RGB555.
SWATCHES=[(0,1,0),(1,0,0),(0,0,1),(1,1,0),(1,0,1),(1,1,1)]
HEAD=107376
END=109488
MAPS=[59032,61080,69272]
def tint(data,index):
    r,g,b=SWATCHES[index]
    out=bytearray(data)
    for i,(pixel,) in enumerate(struct.iter_unpack('>H',data)):
        if pixel & 0xf83e:continue
        v=(pixel>>6)&31
        if not v:continue
        if v==27:v=26
        if index==5:v={22:21,17:16,13:11}.get(v,v)
        struct.pack_into('>H',out,i*2,((r*v)<<11)|((g*v)<<6)|((b*v)<<1)|(pixel&1))
    return bytes(out)

def variants(model,profile,*,baseline=None):
    if baseline is not None:
        # Only the ball vertices and its placement are changing. The head lists must be exact.
        assert len(model)==len(baseline) and model[HEAD:END]==baseline[HEAD:END]
        assert all(model[m:m+2048]==baseline[m:m+2048] for m in MAPS)
    assert hashlib.sha256(baseline if baseline is not None else model).hexdigest()=='d14e98338328d02668acc958d8e787f6f8284726a711336a79d842716f153f83'
    links=chain(model,profile['donor']['character']['table_head'])
    fields=[x for x in links if HEAD<=x<END]
    assert sorted(target(model,x) for x in fields if model[x-4]==0xfd)==MAPS
    assert model[END-8]==0xdf and len(fields)>3
    out=bytearray(model)
    heads=[HEAD]
    for index in range(1,6):
        images={}
        for src in MAPS:
            images[src]=len(out)
            out.extend(tint(model[src:src+2048],index))
        offset=len(out)
        heads.append(offset)
        out.extend(model[HEAD:END])
        for f in fields:
            address=offset+f-HEAD
            dest=target(model,f)
            struct.pack_into('>H',out,address+2,images.get(dest,dest)//4)
            struct.pack_into('>H',out,links[-1],address//4)
            links.append(address)
    struct.pack_into('>H',out,links[-1],0xffff)
    assert len(out)<0x3fffc and chain(out,4)==links
    return bytes(out),heads
