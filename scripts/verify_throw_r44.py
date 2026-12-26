"""Guard the exact R43 -> R44 binary delta and run the existing release checks."""
import os
import re
import shutil
import subprocess
import sys

from build_throw_r44 import (BASE, DEST, WORK, OUT, OLD, ROM, R43, ROOT, SOURCE,
                             RELEASE, TARGETS, MANIFESTS, digest, read, write, inventory, mundo_manifest)


def compare():
    assert digest(OLD / ROM) == R43
    b = read(OUT / 'build.json')
    assert digest(OUT / ROM) == b['rom_sha256']
    assert digest(OUT / 'symbols.log') == b['symbols_sha256']
    assert b['packages'] == read(OLD / 'build.json')['packages']
    assert read(OUT / 'sram-layout.json') == read(OLD / 'sram-layout.json')
    assert digest(WORK / 'src/InputDelay.asm') == digest(WORK / 'smashremix/src/InputDelay.asm') == digest(ROOT / 'src/InputDelay.asm')
    metadata = read(OUT / 'metadata.json')
    for n, compiled in b['inputs'].items():
        current = dict(compiled)
        if n in MANIFESTS:
            key = MANIFESTS[n]
            assert current[key] == metadata[n]['before']
            current[key] = metadata[n]['after']
            updated = read(WORK / 'extra_characters' / n / key)
            if n == 'DrMundo':
                assert updated == mundo_manifest()
            else:
                prev = read(SOURCE / 'extra_characters' / n / key)
                prev['gait']['hashes'][n + 'Grabs.asm'] = current[n + 'Grabs.asm']
                assert updated == prev
        original = inventory(SOURCE / 'extra_characters' / n)
        assert current == inventory(WORK / 'extra_characters' / n)
        assert original.keys() == current.keys()
        assert {k for k in original if original[k] != compiled[k]} == ({n + 'Grabs.asm'} if n in TARGETS else set()), n
    original = bytearray((OLD / ROM).read_bytes())
    candidate = (OUT / ROM).read_bytes()
    assert len(original) == len(candidate)
    probes = read(ROOT / 'artifacts/throw-audit/native.json')['artifacts/boris-r43-dec22/candidate']
    assert probes['rom_sha256'] == R43
    changed = {}
    for name in TARGETS:
        pc = int(probes['slots'][b['packages'][name.upper()] + ' ' + name.upper()]['corrected_in_memory'], 16)
        offset = 0x03C00000 + pc - 0x80400000
        assert original[offset:offset+4].hex() == 'ac8809d8'
        assert candidate[offset:offset+4].hex() == 'ac8809dc'
        original[offset+3] = 0xDC
        changed[name] = dict(address=hex(pc), byte=hex(offset+3))
    assert original == candidate, 'Unexpected changes outside the four stores'
    write(OUT / 'comparison.json', dict(rom=b['rom_sha256'], base=R43, identical_save_layout=True,
                                         crc_changed=False, changes=changed, passed=True))
    print('Exact binary comparison passed', changed, flush=True)


def check(*args):
    subprocess.run([sys.executable, '-B', '-u', *args], cwd=ROOT, check=True)


def check_sources():
    suites = ('tests.test_achilles_attacks.AchillesAttackDataTests',
              'tests.test_achilles_combat.AchillesCombatDataTests',
              'tests.test_achilles_recovery.AchillesRecoveryDataTests',
              'tests.test_achilles_signatures.AchillesDataTests',
              'tests.test_scorpion_grabs', 'tests.test_subzero_grabs', 'tests.test_drmundo_grabs')
    with (OUT / 'fighter-sources.log').open('w') as stream:
        subprocess.run([sys.executable, '-B', '-m', 'unittest', '-v', *suites], cwd=WORK,
                       stdout=stream, stderr=subprocess.STDOUT, check=True)
    assert re.search(r'Ran 20 tests .*?\n\s*OK\s*$', (OUT / 'fighter-sources.log').read_text())


def check_scorpion():
    from check_throw_pair import play
    # At this spacing the hand passes over a standing Puff. Give P2 a jump
    # input as the grab starts and require the normal collision and capture.
    trace = play(OUT, 'Scorpion', 10, 120, 'back', jump_at=0)
    write(OUT / 'Scorpion-jump-back.json', trace)


def qualify():
    sha = digest(OUT / ROM)
    record = read(OUT / 'build.json')
    assert sha == record['rom_sha256']
    assert digest(OUT / 'symbols.log') == record['symbols_sha256']
    for key in ('compare', 'boot', 'throw', 'release', 'sources', 'castle', 'tests', 'unit', 'heap', 'tag'):
        assert (OUT / (key + '.ok')).read_text() == sha, key
    comparison = read(OUT / 'comparison.json')
    assert comparison['passed'] and comparison['rom'] == sha
    assert comparison['identical_save_layout'] and set(comparison['changes']) == set(TARGETS)
    boot = read(OUT / 'boot.json')
    assert boot['offline_boot_checks_passed'] and boot['rom_sha256'] == sha
    castle = read(OUT / 'castle.json')
    assert castle['passed'] and castle['candidate']['rom'] == sha
    dispatch, = read(OUT / 'dispatch.json').values()
    assert dispatch['rom_sha256'] == sha and not dispatch['affected']
    assert len(dispatch['slots']) == 126 and dispatch['symbols_sha256'] == record['symbols_sha256']
    assert all(len(row['cases']) == 4 and all(len(trace) == 1 for trace in row['cases'].values())
               for row in dispatch['slots'].values())
    release = read(OUT / 'release.json')
    assert release['passed'] and release['rom'] == sha and len(release['rows']) == 16
    assert {(r['fighter'], r['facing'], r['action']) for r in release['rows']} == {
        (name, facing, slot) for name in TARGETS for facing in (-1, 1) for slot in ('THROW_F', 'THROW_B')}
    from tests.blitz_mips import symbols
    labels = symbols(OUT / 'symbols.log')
    for name in TARGETS:
        row = dispatch['slots'][record['packages'][name.upper()] + ' ' + name.upper()]
        # Scorpion's grab code is nested under an additional assembler scope.
        handler, = [pc for symbol, pc in labels.items()
                    if symbol.split('.')[-2:] == [name + 'Grabs', 'wait_interrupt_']]
        assert row['exit'] == '0x0' and int(row['input'], 16) == handler
    tag = read(OUT / 'tag.json')
    assert tag['passed'] and tag['rom'] == sha and len(tag['rows']) == 4
    assert read(OUT / 'motion-heap.json')['rom_sha256'] == sha
    scorpion = read(OUT / 'Scorpion-jump-back.json')
    assert scorpion['passed'] and scorpion['rom'] == sha and scorpion['actor'] == 'Scorpion'
    assert scorpion['roster'] == [int(record['packages']['SCORPION'], 16), 10, 0, 8]
    assert scorpion['direction'] == 'back' and scorpion['opponent_jump_tick'] == 0
    assert scorpion['frames'][-1][1]['percent'] == 9
    assert all(p['air'] and not p['held'] and not p['catch'] for p in scorpion['movement'][-1][:2])
    with (OUT / 'skellington-tests.log').open('w') as stream:
        subprocess.run([sys.executable, '-B', 'tests/test_skellington_back_throw.py',
                        '--rom', OUT / ROM, '--symbols', OUT / 'symbols.log'],
                       cwd=ROOT, check=True, stdout=stream, stderr=subprocess.STDOUT)
    assert re.search(r'Ran 6 tests .*?\n\s*OK\s*$', (OUT / 'skellington-tests.log').read_text())
    pair = read(OUT / 'Skellington-throws.json')
    assert pair['passed'] and pair['rom'] == sha and pair['actor'] == 'Skellington'
    assert set(pair['throws']) == {'back', 'forward'}
    for key, trace in pair['throws'].items():
        assert trace['passed'] and trace['rom'] == sha
        assert trace['roster'] == [int(record['packages']['SKELLINGTON'], 16), 10, 0, 8]
        assert trace['facing'] == (1 if key == 'forward' else -1)
        frames = trace['frames']
        assert frames[-1][1]['percent'] == 10
        assert frames[trace['release']][1]['x'] < frames[-1][1]['x']
        assert all(row['air'] for row in trace['movement'][-1][:2])
    grabs = read(OUT / 'grabs.json') if (OUT / 'grabs.json').exists() else None
    if grabs:
        assert grabs['passed'] and grabs['rom'] == sha and len(grabs['traces']) == 144
    write(OUT / 'qualification.json', dict(passed=True, rom=sha, version='R44', release=RELEASE,
          comparison=comparison, boot=True, regressions=81, other_fighter_tests=22, castle_static=True,
          memory_fighters=126, tag_team=4, dispatch_cases=504, skellington_checks=6,
          throw_to_next_grab=len(release['rows']), fighter_source_checks=20,
          scorpion_back_throw=dict(opponent='Jigglypuff', damage=9, both_jump=True),
          fighter_ids={name: record['packages'][name.upper()] for name in TARGETS},
          four_player_rightward=['back', 'forward'], ninja_grab_checks=grabs['tests'] if grabs else None,
          manual_emulator=None, manual_N64=None))


if __name__ == '__main__':
    if not __debug__ or os.environ.get('BLITZ_HEAVY_LOCK_HELD') != '1':
        sys.exit('Use the heavy resource lease with assertions enabled')
    sys.path.insert(0, str(ROOT))
    gates = sys.argv[1:] or ['compare', 'boot', 'throw', 'release', 'sources', 'castle', 'tests', 'unit', 'heap', 'tag']
    # Reuse the frozen R43 release runner, which resolves the build next to it.
    driver = DEST / 'verify.py'
    if not driver.exists():
        shutil.copyfile(BASE / driver.name, driver)
    assert digest(driver) == digest(BASE / driver.name)
    for key in gates:
        if key == 'compare':
            compare()
        elif key == 'throw':
            check(ROOT / 'scripts/audit_grab_wait.py', '--report', OUT / 'dispatch.json', OUT)
        elif key == 'release':
            check(ROOT / 'scripts/check_throw_release.py')
        elif key == 'sources':
            check_sources()
        elif key == 'scorpion':
            check_scorpion()
        elif key == 'skellington':
            check(ROOT / 'scripts/check_throw_pair.py', OUT, 'Skellington')
        elif key == 'castle':
            check(WORK / 'scripts/cu_chulainn/r38/check_castle.py', '--candidate', OUT,
                  '--package', WORK / 'extra_characters/Bomberman', '--output', OUT / 'castle.json')
        elif key == 'qualify':
            qualify()
        elif key in ('boot', 'tests', 'unit', 'heap', 'tag'):
            check(driver, key)
        else:
            sys.exit('Unknown check ' + key)
        (OUT / (key + '.ok')).write_text(digest(OUT / ROM))
        print(key, 'passed', flush=True)
