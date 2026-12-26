"""Promote the exact unified cartridge, leaving the previous local ROM available."""
import argparse
import re
import shutil
from builder import BASE, ROOT, DEST, W, OUT, ROM, RELEASE, b, digest, lease, read, write
from rebuild import CARTRIDGE


def qualify(rebuild):
    lease()
    b.delay()
    prior = read(BASE/'qualification.json')
    info = read(OUT/'build.json')
    assert prior['passed'] and prior['fighter_slots'] == 131
    assert digest(BASE/ROM) == prior['rom']
    assert digest(OUT/ROM) == info['rom_sha256'] == CARTRIDGE
    assert digest(rebuild/RELEASE) == CARTRIDGE
    for name, key in [('symbols.log', 'symbols'), ('sources.json', 'inputs'), ('File.asm', 'file_definitions')]:
        assert digest(OUT/name) == info[key + '_sha256']
    assert (rebuild/'candidate/File.asm').read_bytes() == (OUT/'File.asm').read_bytes()
    assert read(rebuild/'candidate/build.json')['packages'] == info['packages']
    sram = read(OUT/'sram-layout.json')
    assert sram['profile'] == 'banked96' and sram['identity_subject']['fighter_slots'] == 132
    assert sram == read(rebuild/'candidate/sram-layout.json')
    assert sram['identity_u64'] == 'f6c11c6fedc5787e'
    inputs = read(OUT/'sources.json')
    assert set(inputs) == set(prior['extras']) | {'Gyarados'}
    assert len(inputs) == 35
    for name, files in inputs.items():
        runtime = b.inventory(W/'extra_characters'/name)
        assert runtime == b.inventory(rebuild/'workspace/extra_characters'/name)
        assert all(files[rel] == value for rel, value in runtime.items())
    gates = list(prior['gates'])
    new = ['blitz', 'gyarados', 'mises', 'rodman', 'zangief']
    assert len(gates) == 24
    for gate in gates + new:
        assert (OUT/(gate + '.ok')).read_text() == CARTRIDGE, gate
    assert re.search(r'^Ran 81 tests in .*\n\s*OK$', (OUT/'regressions.log').read_text(), re.M)
    boot = read(OUT/'boot.json')
    assert boot['offline_boot_checks_passed'] and boot['rom_sha256'] == CARTRIDGE
    assert read(OUT/'landing.json')['rom'] == read(OUT/'sprites.json')['rom_sha256'] == CARTRIDGE
    assert read(DEST/'after.json')['sha256'] == read(DEST/'pressure.json')['sha256'] == CARTRIDGE
    assert read(OUT/'queues.json')['sha256'] == CARTRIDGE
    assert len(read(OUT/'portraits.json')['bonus_order']) == 40
    dispatch = read(OUT/'dispatch.json')
    assert not dispatch['affected'] and len(dispatch['slots']) == 132
    assert all(len(r['cases']) == 4 for r in dispatch['slots'].values())
    tags = read(OUT/'tag.json')['rows']
    assert len(tags) == 9 and all(r['completed'] for r in tags)
    reach = read(DEST/'Dragonite/reach.json')
    assert reach['sha256'] == CARTRIDGE
    assert all(r['fighters'] == 129 and not r['misses'] for r in reach['tests'].values())
    assert read(OUT/'Scorpion-jump-back.json')['passed']
    assert read(OUT/'Skellington-throws.json')['passed']
    result = dict(passed=True, version='R50', rom=CARTRIDGE, release=RELEASE, parent=prior['rom'],
                  fighter_slots=132, extras={n: info['packages'][n.upper()] for n in inputs},
                  gates=gates, incoming_tests=new, save_layout=sram['identity_SHA256'],
                  sram_identity=sram['identity_u64'], tag_team=len(tags),
                  dispatch_cases=528, regressions=81, rebuilt_from_git=str(rebuild/RELEASE),
                  bonus_order=read(OUT/'portraits.json')['bonus_order'],
                  animations=read(OUT/'payloads.json')['animations'], manual_emulator=None, manual_N64=None)
    write(OUT/'qualification.json', result)


if __name__ == '__main__':
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rebuild', type=Path, help='Output folder from rebuild.py')
    qualify(parser.parse_args().rebuild.resolve())
    target = ROOT/'Playtest'/RELEASE
    tmp = target.with_suffix('.partial')
    assert not target.exists() and not tmp.exists()
    shutil.copyfile(OUT/ROM, tmp)
    assert digest(tmp) == read(OUT/'qualification.json')['rom'] == CARTRIDGE
    tmp.rename(target)
    print(target, digest(target))
