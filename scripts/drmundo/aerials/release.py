"""After the ROM GrabWait dispatch check, test handoff and release on the same build."""
from native import *
from tests.test_drmundo_grabs_runtime import MundoGrabRuntimeTests,AnchorRom,N64,SSBtbl,GRABS
h=setup(MundoGrabRuntimeTests(),AnchorRom(rom))
h.profile=read(PKG/'profile.json')
h.struct=h.label('DRMUNDO_character_struct','Character')
h.table=SSBtbl.fromROM(N64(h.rom.data))
h.main=bytes(h.table[h.rom.word(h.struct)].extract('data'))
h.attrs=h.rom.word(h.struct+0x60)
h.size=struct.unpack_from('>f',h.main,h.attrs)[0]
h.geometry=info['grab_geometry']
h.tracks={s:(PKG/'animations'/(s+'.bin')).read_bytes() for s in GRABS}
h.body=bytes(h.table[h.rom.word(h.struct+0xc)].extract('data'))
assert h.size>1 and h.attrs==h.profile['engine']['attribute_offset']
passed=[]
for test in (h.test_real_wait_input_and_bthrow_entry_world_hand_continuity,
             h.test_real_release_damage_once_both_directions_and_terminal_clocks,
             h.test_actual_takeover_and_native_ko_separation_never_release_new_owner,
             h.test_missing_release_valid_initial_zero_then_finite_no_damage_separation):
    test()
    passed.append(test.__name__)
    print(passed[-1],'passed')
save(d/'release.json',dict(sha256=g['sha256'],passed=passed))
