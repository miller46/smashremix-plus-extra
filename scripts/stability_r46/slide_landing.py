"""Replay Sub-Zero's interrupted landing from the two Project64 captures.

Use the compiled move, native collision dispatcher and native SetGround.
Supply the floor query result and stop at the common status transition.
"""
import sys
from pathlib import Path
import struct

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tests.blitz_mips import Mips, STACK, symbols
from tests.test_css_preview_runtime import CssRom
from build_roster_r45 import digest, read, write, ROM


def replay(folder,capture,fp,fixed):
    info=read(folder/'build.json')
    assert info['rom_sha256']==digest(folder/ROM)
    assert info['symbols_sha256']==digest(folder/'symbols.log')
    image=CssRom(folder/ROM)
    labels=symbols(folder/'symbols.log')
    def address(name):
        return labels['SubZeroSpecials.'+name+'_']
    data=capture.read_bytes()
    def word(a):
        return struct.unpack_from('>I',data,a-0x80000000)[0]
    actor=word(fp+4)
    assert word(actor+0x84)==fp and word(fp+8)==int(info['packages']['SUBZERO'],16)
    assert word(fp+0x24)==word(fp+0x188)==0xE7 and word(fp+0x14C)==1
    assert word(fp+0x9E4)==address('map') and word(fp+0xA0C)==address('cleanup')
    target=address('land')
    bad=target & 0xFFFF0000
    if not fixed:
        assert word(0x80043B04)==bad and word(0x80043B2C)==fp+0x80
    def fixture():
        q=Mips(image)
        for start,size in [(actor,0x90),(fp,0xB50)]:
            q.map(start,data[start-0x80000000:start-0x80000000+size])
        return q
    details=[]
    for port in range(4):
        for contact in (0,1):
            q=fixture()
            q.write(fp+13,port,1)
            q.traps[0x800DE6B0]=lambda c:c.r.__setitem__(2,contact)
            q.traps[0x800DEE54]=lambda c:None
            q.run(address('map'),a0=actor,stop_at=bad)
            if not fixed and contact:
                assert q.pc==bad and q.r[25]==bad and q.r[4]==actor
                assert q.r[31]==0x800DE708 and q.r[29]==STACK-24
            else:
                assert q.r[29]==STACK
                assert q.read(fp+0x14C)==1-contact
                assert [a for a,args in q.calls]==[0x800DE6B0]+[0x800DEE54]*contact
                if contact:
                    assert q.calls[-1][1][0]==actor and q.read(fp+0x148,1)==0
            details.append(dict(port=port+1,contact=contact,callback=hex(q.r[25]) if not fixed and contact else None,
                                returned=q.r[29]==STACK,grounded=q.read(fp+0x14C)==0))
    for move,air,dispatch in [(0xE6,0,0x800DDDDC),(0xEB,0,0x800DDDDC),
                              (0xEB,1,0x800DE80C),(0xEE,1,0x800DE80C),(0xE7,1,0x800DE6E4)]:
        q=fixture()
        q.write(fp+0x14C,air)
        q.write(fp+0x188,move)
        q.write(fp+0x24,move)
        q.run(address('map'),a0=actor,stop_at=dispatch)
        expected=target if air else address('depart')
        if move==0xE7 and not fixed:
            expected=bad
        assert q.pc==dispatch and q.r[5]==expected and q.r[29]==STACK
    q=fixture()
    q.write(fp+0x184,0)
    q.run(address('map'),a0=actor)
    assert not q.calls and q.r[29]==STACK
    return dict(rom=info['rom_sha256'],capture=digest(capture),target=hex(target),
                observed=hex(target if fixed else bad),projection=details)


def check(r46,r47,out):
    # The captures are isolated game memory, never emulator save states.
    original=r46.parent/'live/trigger3/guest.ram'
    mixed=r47.parent/'live/b09/guest.ram'
    a=replay(r46,original,0x802677A0,False)
    b=replay(r47,mixed,0x80268E40,False)
    c=replay(out,mixed,0x80268E40,True)
    assert b['target']==c['target']
    write(out/'landing.json',dict(rom=c['rom'],R46=a,R47=b,R48=c))
    print('Sub-Zero landing',a['observed'],b['observed'],'->',c['observed'])
