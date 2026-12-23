"""Compile a second hand display list from the fitted ClassicSourceWeapon face mask."""
from collections import Counter
import struct
from scripts.blitz_humanoid.profile import chain,target
from scripts.drmundo.native_recovery import triangles

def key(points):
    return tuple(sorted(tuple(point) for point in points))

def companion(model,profile,blade):
    original=target(model,profile['descriptor']['high_offset']+12*44+4)
    links={p:target(model,p) for p in chain(model,4)}
    faces=triangles(model,original)
    assert len(faces)==317 and len(blade)==104
    masked=Counter(map(key,blade))
    keep=[]
    for tri in faces:
        k=key(p for p,c in tri)
        keep.append(not masked[k])
        if masked[k]: masked[k]-=1
    assert sum(keep)==213 and not +masked
    # Preserve every vertex load, tile setup and branch. Filter only TRI1.
    programs={}
    i=0
    def visit(pc):
        nonlocal i
        assert pc not in programs
        commands=programs[pc]=[]
        while True:
            op=model[pc]
            if op!=5 or keep[i]: commands.append(pc)
            if op==5:i+=1
            if op==0xDE:visit(links[pc+4])
            if op==0xDF:return
            pc+=8
    visit(original)
    assert i==317
    out=bytearray(model)
    out.extend(bytes(-len(out)%8))
    starts={}
    for addr,code in programs.items():
        starts[addr]=len(out)
        for pc in code:out.extend(model[pc:pc+8])
    for addr,code in programs.items():
        for n,pc in enumerate(code):
            if pc+4 in links:
                dest=links[pc+4]
                links[starts[addr]+8*n+4]=starts[dest] if model[pc]==0xDE else dest
    assert len(out)<0x3fffc
    fields=list(links)
    for p,q in zip(fields,fields[1:]+[0x3fffc]):
        struct.pack_into('>HH',out,p,q//4,links[p]//4)
    assert triangles(out,original)==faces
    assert triangles(out,starts[original])==[f for f,k in zip(faces,keep) if k]
    return out,dict(armed=original,empty=starts[original],removed=104,remaining=213)
