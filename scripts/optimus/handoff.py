"""Collect one verified single-character build, preserving all previous versions."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.blitz.boot_check import write_profile


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def publish(out):
    folder = out/'candidate'
    package = ROOT/'extra_characters/Optimus'

    def report(name):
        return json.loads((folder/(name+'.json')).read_bytes())

    build = report('build')
    digest = build['rom_sha256']
    rom = folder/'ssb64asm_extra.z64'
    assert sha(rom) == digest and sha(folder/'symbols.log') == build['symbols_sha256']
    assert sha(package/'manifest.json') == build['manifest']
    for name, expected in json.loads((package/'manifest.json').read_bytes())['files'].items():
        assert sha(package/name) == expected, name
    assert sha(ROOT/'src/InputDelay.asm') == build['input_delay']
    boot = report('boot')
    assert boot['rom_sha256'] == report('memory')['rom_sha256'] == digest
    assert boot['offline_boot_checks_passed']
    assert report('sram-layout')['profile'] == 'legacy32'
    assert len(report('routes')) == 76 and len(report('panels')) == 108
    assert len(report('grabs')['release']) == 4
    assert all(player['drive_ticks'] >= 1200 for player in report('gearbox')['players'])
    distance = report('throws-distance')
    assert distance['after']['rom'] == digest
    for key in ('forward','back'):
        assert distance['after'][key]['dx16'] > distance['before'][key]['dx16']
    arcs = report('recovery')
    for key in ('vertical','falling','diagonal'):
        assert arcs['after'][key]['highest'] > arcs['before'][key]['highest']
    replay = report('drive')
    assert replay['rom'] == digest and replay['passed']
    ticks = replay['rows']
    for i in (0,2):
        assert ticks[-1][i]['a'] == 10
        assert all(r[i]['pct']==0 for r in ticks)
        assert ticks[-1][i+1]['pct'] == 19
        assert all(any(r[i]['a'] == action for r in ticks) for action in (0xe6,0xe7,0xe9))
    profile = write_profile(boot, folder)
    target = out/f'OPTIMUS-{out.name}-SRAM32.z64'
    if not target.exists():
        with rom.open('rb') as src, target.open('xb') as dst:
            shutil.copyfileobj(src, dst)
    assert sha(target) == digest
    receipt = dict(build, file=target.name, project64_profile_sha256=sha(profile),
                   checks={k:sha(folder/(k+'.json')) for k in
                       ('boot','drive','gearbox','grabs','memory','panels','routes','sram-layout','contact',
                        'recovery','outward-before','outward-after','throws-distance')},
                   live_play='Project64 and N64 pending')
    (folder/'handoff.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(target, digest)


if __name__ == '__main__':
    publish(ROOT/'artifacts/optimus'/sys.argv[1])
