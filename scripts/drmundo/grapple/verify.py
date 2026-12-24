"""Validate the four native routes, held sentinel and every inspection sample."""
from scripts.drmundo.grapple.clinic import *
from scripts.drmundo.grapple.hold import rotations
from scripts.blitz_humanoid.animation import decode_tracks
import struct

def verify_grabs(folder,pkg,rom,L,files):
    manifest=read(pkg/'source-manifest.json')
    data=manifest['grapple']
    assert data['actions']==SLOTS
    assert manifest['grab_runtime_identity']['artifact_sha256']==digest(pkg/'DrMundoGrabs.asm')
    assert rom.word(0x80128dd8+168*20)>>22==0x3fe
    # Repeat the original failure condition on every scoped build. The
    # outgoing callback flag must stay set while the throw is selected.
    from scripts.audit_grab_wait import Capture,probe
    own=rom.fighter_id(L['Character.DRMUNDO_character_struct'])
    dispatch=probe(Capture(folder/'ssb64asm_extra.z64',rom.source),L,own)
    assert not dispatch['recursive'] and dispatch['exit']=='0x0'
    assert int(dispatch['input'],16)==L['DrMundoGrabs.wait_interrupt_']
    for case,requests in dispatch['cases'].items():
        assert len(requests)==1 and int(requests[0][0],16)==(170 if case.endswith('back') else 169)
    save(folder/'grab-dispatch.json',dict(fighter=hex(own),**dispatch))
    rows=rotations(data['hold'],(pkg/'animations/GRAB_PULL.bin').read_bytes())
    table=L['DrMundoGrabs.inspection']
    for i,values in enumerate(rows):
        assert rom.block(table+i*48,48)==struct.pack('>12I',*values)
    for slot,a in SLOTS.items():
        row=0x80128dd8+a*20
        addr=L['Character.DRMUNDO_param_array']+12*(rom.word(row)>>22)
        pc=L['DrMundoGrabsData.'+slot.lower()]
        assert [rom.word(addr+i) for i in (0,4,8)]==[files['DRMUNDO_ANIM_'+slot],pc,0x10000001]
        path=pkg/'animations'/(slot+'.bin')
        item=manifest['animations'][slot]
        assert digest(path)==item['sha256'] and dict(item['markers'])==markers(slot)
        assert all(tr.duration==GRABS[slot]['duration'] and not tr.loop for tr in decode_tracks(path.read_bytes(),26).values())
        if 'release' in GRABS[slot]:
            ptr=L['DrMundoGrabsData.'+slot.lower()+'_descriptor']
            m=GRABS[slot]
            assert struct.unpack('>14i',rom.block(ptr,56))==(52,m['damage'],m['angle'],m['kbg'],0,m['bkb'],0,-1,0,361,0,0,20,0)
    print('Capture, both throw descriptors and 61 inspection samples matched.')
