"""Check ROM geometry, weapon rotations and costs without starting a match."""
from rebuild_fx import *
import check
from scripts.audit_grab_wait import probe,Capture
from tests.blitz_mips import symbols
from scripts.blitz.boot_check import audit
from scripts.drmundo.grapple.verify import verify_grabs
from embers import make
import struct

def decode(rom,pc):
    def pair(addr):return struct.unpack('>II',rom.block(addr,8))
    assert [pair(pc+i*8) for i in range(5)]==[
        (0xe7000000,0),(0xd7000000,0),(0xd9fcf9ff,0x200005),
        (0xfcffffff,0xfffe793c),(0xe200001c,0x005049d8)]
    pc+=40
    tris=[]
    for _ in range(256):
        w,arg=pair(pc)
        pc+=8
        if w==0xe7000000:
            assert pair(pc)==(0xd9ffffff,0x20400) and pair(pc+8)==(0xdf000000,0)
            return tris
        if w>>24==1:
            count=w>>12&255
            assert 3<=count<=30 and (w&255)==count*2 and not arg%8
            v=[list(row) for row in struct.iter_unpack('>3h6x4B',rom.block(arg,count*16))]
            continue
        assert w>>24 in (5,6)
        for bits in ([w,arg] if w>>24==6 else [w]):
            assert not bits&0x010101
            tris.append([v[bits>>i&127] for i in (17,9,1)])
    raise AssertionError('unterminated fire display list')

def verify():
    data=read(dest/'build.json')
    r=dest/'ssb64asm_extra.z64'
    s=dest/'symbols.log'
    boot=audit(r,s)
    assert data['sha256']==boot['rom_sha256']
    save(dest/'boot.json',boot)
    check.WORK=work
    check.PKG=ROOT/name
    check.OUT=area
    sys.argv[1:]=['M09','--installed','quick']
    check.check()
    L=check.L
    rom=check.image
    assert 'DrMundoSpecials.tilt' in L
    assert rom.word(L['DrMundoSpecials.projectile']+16)==0x1c000000
    assert rom.word(L['MundoFire.projectile']+16)==0x1c000000
    art,frames=make()
    assert (ROOT/name/'burn_data.asm').read_text()==art
    decoded=[]
    for k in range(12):
        pc=rom.word(L['MundoFireArt.frames']+4*k)
        assert pc==L['MundoFireArt.frame'+str(k)]
        decoded.append(decode(rom,pc))
    assert decoded==frames==read(dest/'fire.json')
    files={k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(dest/'File.asm').read_text())}
    verify_grabs(dest,ROOT/name,rom,L,files)
    save(dest/'checks.json',dict(sha256=data['sha256'],id=data['id'],spin_samples=280,
        period=18,weapon_scale_pointer='preserved',fire_triangles=[len(t) for t in decoded],
        cost=list(range(0,180,20)),self_total=9,enemy_hit=3,rehit=30,
        boundaries='Compiled callbacks and decoded geometry. No match, emulator, GPU or hardware testing.'))
    print('All 12 flame lists matched. Boot, throw protections, timing and draw fields passed.')
if __name__=='__main__':verify()
