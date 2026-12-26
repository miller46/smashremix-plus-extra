"""Additional native callback and attachment checks on the merged cartridge."""
from builder import HERE, ROOT, DEST, OUT, ROM, W, adapt, digest, lease, read, write
import os
from pathlib import Path
import re
import subprocess
import sys
from unittest.mock import patch

from tests.blitz_mips import CompiledRom, symbols
from tests.css_native_files import compiled_file_table
from tests.test_css_preview_runtime import CssRom

R, S = OUT/ROM, OUT/'symbols.log'
info = read(OUT/'build.json')
sha = info['rom_sha256']
assert digest(R) == sha and digest(S) == info['symbols_sha256']


def blitz():
    sys.path.insert(0, str(ROOT/'tests'))
    from tests import test_skellington_back_throw as fixture
    case = fixture.SkellingtonBackThrowTests()
    case.rom = fixture.ThrowRom(R)
    case.own = labels['Character.BLITZ_character_struct']
    case.own_id = image.fighter_id(case.own)
    case.hand_offset = 0x928
    case.labels = labels.copy()
    for action, suffix, flag in ((0xa9, 'F', 1), (0xaa, 'B', 2)):
        script = labels[f'BlitzMovesData.THROW_{suffix}_moveset']
        args, callbacks = case.parameters(action)
        assert args[1] == script and callbacks[0] == 0x8014a0c0
        assert image.word(script+12) == 0x5c000000 + flag
        data = image.word(script+4)
        assert image.word(data+4) == 11 and image.word(data+8) == 45
        case.labels[f'SkellingtonMovesData.THROW_{suffix}_moveset'] = script
    case.test_wrapping_hand_attachment_is_local_to_own_forward_and_back_throws()
    case.test_real_native_update_releases_once_in_both_directions_and_facings()
    case.test_real_native_victim_velocity_matches_selected_throw_in_both_facings()


def gyarados():
    sys.path[:0] = [str(HERE.parent/'gyarados/stadium'), str(ROOT/'tests'), str(HERE.parent/'ssb64_model')]
    sys.argv = ['check', str(folder), '--cpu']
    import check
    for p, name in ((R, ROM), (S, 'logfile.log'), (OUT/'File.asm', 'File.asm')):
        link = folder/name
        if not link.exists():
            os.link(p, link)
        assert link.samefile(p)
    inputs = read(OUT/'sources.json')['Gyarados']
    write(folder/'build.json', dict(sha256=sha, fighter_id=info['packages']['GYARADOS'],
                                    inputs={str(Path(k)): v for k, v in inputs.items()}))
    check.check(folder)


def mises():
    sys.path[:0] = [str(HERE.parent/'mises/seminar'), str(ROOT/'tests'), str(HERE.parent/'base_human')]
    import check_rom
    base = labels['Character.MISES_character_struct']
    main = bytes(compiled_file_table(image)[image.word(base)].extract('data'))
    resident(check_rom.CompiledRom)
    check_rom.callbacks(R, labels, base, image.fighter_id(base), main)


def rodman():
    sys.path[:0] = [str(HERE.parent/'base_human'), str(ROOT/'tests')]
    from scripts.rodman.foundation.audit import preview
    table = compiled_file_table(image)
    files = dict(re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)', (OUT/'File.asm').read_text()))
    ball = bytes(table[int(files['RODMAN_FILE_BASKETBALL'], 16)].extract('data'))
    assert ball == (W/'build/extra_characters/Rodman/basketball.bin').read_bytes()
    # Both load orders exercise the actual per-port preview allocator.
    rows = {}
    for name in ('RODMAN', 'GYARADOS', 'ZANGIEF', 'BLITZ', 'MISES'):
        rows[name] = preview(image, labels, int(info['packages'][name], 16))
    write(folder/'previews.json', rows)


def zangief():
    sys.path[:0] = [str(HERE.parent/'base_human'), str(ROOT/'tests')]
    from scripts.base_human import throws
    from scripts.zangief.cyclone.audit import exercise
    from scripts.zangief.cyclone.pair import verify
    table = compiled_file_table(image)
    profile = read(ROOT/'extra_characters/Zangief/profile.json')
    params = R, labels, table, {'Zangief': {'scale': 1.08}}, profile
    with patch.object(throws, 'exercise', exercise):
        results = throws.test_release(*params)
    assert len(results) == 4
    write(folder/'releases.json', results)
    sizes = dict(small={'scale': .7}, mirror={'scale': 1.08}, large={'scale': 1.41})
    with patch.object(throws, 'attach', lambda case, _: verify(case, sizes)):
        cases = throws.test_release(*params, paired=True)
    assert len(cases) == 24
    write(folder/'attachments.json', cases)


def resident(cls):
    native = cls.offset
    cls.offset = staticmethod(lambda a: image.offset(a) if 0x80400000 <= a < 0x80800000 else native(a))


if __name__ == '__main__':
    lease()
    if len(sys.argv) == 1:
        failed = []
        for name in ('blitz', 'gyarados', 'mises', 'zangief', 'rodman'):
            receipt = OUT/(name+'.ok')
            if receipt.exists() and receipt.read_text() == sha:
                continue
            status = subprocess.run([sys.executable, '-B', '-u', __file__, name], cwd=ROOT)
            if status.returncode:
                failed.append(name)
        if failed:
            raise SystemExit('Failed ' + ', '.join(failed))
    else:
        name = sys.argv[1]
        print('Testing', name, flush=True)
        folder = DEST/'checks'/name
        folder.mkdir(parents=True, exist_ok=True)
        image, labels = CssRom(R), symbols(S)
        resident(CompiledRom)
        globals()[name]()
        (OUT/(name+'.ok')).write_text(sha)
        print('Passed', name, flush=True)
