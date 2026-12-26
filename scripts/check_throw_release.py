"""Exercise R44's compiled hold, throw events, damage and next grab in one fixture.

Use the matched fighter test fixtures for status/resource loading, collision,
joint matrices and damage services. audit_grab_wait.py separately exercises the
real SetStatus prologue (including the outgoing callback) for every slot.
"""
import math
import os
import struct
import sys

from build_throw_r44 import WORK, OUT, ROM, TARGETS, digest, read, write

sys.path[:0] = [str(WORK), str(WORK / 'tests'), str(WORK / 'scripts/ssb64_model')]
from tests import test_achilles_recovery as achilles, test_drmundo_grabs_runtime as mundo
from tests import test_scorpion_grabs_runtime as scorpion, test_subzero_grabs_runtime as subzero
from tests.blitz_mips import symbols
from tests.css_native_files import compiled_file_table
from tests.test_css_preview_runtime import CssRom


def load_case(name, module, suite, build, labels):
    # Retain each fixture's resident math routines and use the full ROM's DMA
    # address for the expansion. Single-fighter images have a different map.
    resident = achilles.kit.AchillesRom if module is achilles else module.AnchorRom

    class Image(CssRom):
        def offset(self, address):
            if 0x80400000 <= address < 0x80800000:
                return super().offset(address)
            return resident.offset(address)

    case = suite()
    case.rom = Image(OUT / ROM)
    case.labels = labels
    case.package = WORK / 'extra_characters' / name
    case.struct = labels[f'Character.{name.upper()}_character_struct']
    case.own_id = case.rom.fighter_id(case.struct)
    assert case.own_id == int(build['packages'][name.upper()], 16)
    case.table = compiled_file_table(case.rom)
    case.main = bytes(case.table[case.rom.word(case.struct)].extract('data'))
    case.attrs = case.rom.word(case.struct + 0x60)
    case.size = struct.unpack_from('>f', case.main, case.attrs)[0]
    case.profile = read(case.package / 'profile.json')
    case.tracks = {}
    for action, slot in [(0xA6, 'GRAB'), (0xA7, 'GRAB_PULL'), (0xA9, 'THROW_F'), (0xAA, 'THROW_B')]:
        motion = case.rom.word(0x80128DD8 + action * 20) >> 22
        param = labels[f'Character.{name.upper()}_param_array'] + motion * 12
        raw = bytes(case.table[case.rom.word(param)].extract('data'))
        assert raw == (case.package / 'animations' / (slot + '.bin')).read_bytes()
        case.tracks[slot] = scorpion.decode_tracks(raw, 26) if module is scorpion else raw
    return case


def exercise(name, module, case, facing, back):
    obj, fp, target = module.O, module.FP, module.VFP
    moves = module.RECOVERY if module is achilles else module.GRABS
    slot, action = ('THROW_B', 0xAA) if back else ('THROW_F', 0xA9)
    move = moves[slot]
    label = case.grablabel if module is achilles else case.label
    if module is achilles:
        cpu = case.fixture()
        cpu.write(fp + 0x44, facing)
        cpu.float_at(module.TOP + 0x34, facing * math.pi / 2)
        case.capture(cpu)
        cpu.float_at(obj + 0x78, -1)
        cpu.run(label('pull_main_'), a0=obj)
    else:
        cpu = case.fixture(facing=facing)
        case.held(cpu)
    cpu.run(cpu.read(target + 0x9E0), a0=module.V)  # Finish the victim's pull too.
    assert cpu.read(fp + 0x24) == 0xA8 and cpu.read(target + 0x24) == 0xAC
    assert cpu.read(fp + 0x9D8) == 0 and cpu.read(fp + 0x9DC) == label('wait_interrupt_')
    cpu.write(fp + 0xB18, 32)
    cpu.write(fp + 0x1C2, facing * (-80 if back else 80), 1)
    cpu.write(fp + 0x1C4, 0, 1)
    cpu.run(cpu.read(fp + 0x9DC), a0=obj)
    assert cpu.read(fp + 0x24) == action and cpu.read(target + 0x24) == 0xBA
    assert cpu.read(fp + 0x9D4) == label('throw_main_')
    assert cpu.read(fp + 0x9D8) == cpu.read(fp + 0x9DC) == 0
    signals = []
    for tick in range(1, move['duration'] + 1):
        cpu.float_at(obj + 0x78, tick)
        cpu.run(0x800E02A8, a0=obj)  # Interpret the actual moveset, including flag 2.
        flag = cpu.read(fp + 0x184)
        if flag:
            signals.append((tick, flag))
            if module is not achilles:
                case.set_pose(cpu, slot, tick)
        cpu.run(cpu.read(fp + 0x9D4), a0=obj)
        if cpu.read(fp + 0x24) != action:
            break
    assert signals == [(move['release'], 2 if back else 1)], signals
    assert cpu.percent == [(target, move['damage'])] and len(cpu.damage) == 1, cpu.damage
    assert cpu.damage[0]['lr'] == (facing if back else -facing) & 0xFFFFFFFF
    assert cpu.read(fp + 0x840) == cpu.read(target + 0x844) == cpu.read(fp + 0x184) == 0
    assert cpu.read(fp + 0x24) in (0xA, 0xE), hex(cpu.read(fp + 0x24))
    cpu.write(fp + 0x1C2, 0, 1)
    cpu.run(0x80149BA8, a0=obj)
    for frame in range(1, moves['GRAB']['on'] + 1):
        cpu.float_at(obj + 0x78, frame)
        cpu.run(0x800E02A8, a0=obj)
    cpu.run(cpu.read(fp + 0x9D4), a0=obj)
    assert cpu.read(fp + 0x24) == 0xA6 and cpu.read(fp + 0x294)
    assert cpu.read(fp + 0x83C) == label('capture_') and len(cpu.damage) == 1
    return dict(fighter=name, facing=facing, action=slot, release=signals[0][0],
                damage=cpu.damage[0]['damage'], next_search=frame)


def main():
    build = read(OUT / 'build.json')
    assert digest(OUT / ROM) == build['rom_sha256']
    assert digest(OUT / 'symbols.log') == build['symbols_sha256']
    subzero.ice.ROM = str(OUT / ROM)
    subzero.ice.SYMBOLS = str(OUT / 'symbols.log')
    labels = symbols(OUT / 'symbols.log')
    suites = [(achilles, achilles.AchillesRecoveryCompiledTests), (mundo, mundo.MundoGrabRuntimeTests),
              (scorpion, scorpion.ScorpionGrabRuntimeTests), (subzero, subzero.SubZeroGrabRuntimeTests)]
    rows = []
    for name, (module, suite) in zip(TARGETS, suites, strict=True):
        case = load_case(name, module, suite, build, labels)
        for facing in (1, -1):
            for back in (True, False):
                rows.append(exercise(name, module, case, facing, back))
                print(rows[-1], flush=True)
    write(OUT / 'release.json', dict(rom=build['rom_sha256'], passed=True, rows=rows))


if __name__ == '__main__':
    if not __debug__ or os.environ.get('BLITZ_HEAVY_LOCK_HELD') != '1':
        sys.exit('Use the heavy resource lease with assertions enabled')
    main()
