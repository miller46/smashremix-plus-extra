"""Exercise the compiled GrabWait input and exit paths without running a match.

Pass captured build folders containing a ROM, matching symbols and receipts.
Exit nonzero for recursive throws unless --historical is used for old builds.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tests.blitz_mips import CompiledRom, Mips, STACK, symbols
from tests.css_native_files import compiled_fighter_count


GRAB_WAIT, CAPTURE_WAIT = 0xA8, 0xAC
EXIT, INPUT = 0x9D8, 0x9DC
OBJ, FP, VICTIM, PUFF, ATTR, V_ATTR, PARTS = range(0x81000000, 0x81007000, 0x1000)


class Capture(CompiledRom):
    def __init__(self, path, dma):
        super().__init__(path)
        self.dma = dma

    def offset(self, address):
        if 0x80400000 <= address < 0x80800000:
            return address - 0x80400000 + self.dma
        return super().offset(address)


class StopSelection(Exception):
    """Stop at a nested request or immediately after the first status write."""


def fixture(image, labels, fighter, facing, direction, correction):
    cpu = ThrowCPU(image)
    for key in ('Command.translation_multiplier_.multiplier_table', 'CharEnvColor.moveset_table'):
        table = labels[key]
        cpu.map(table, image.block(table, 16))
    cpu.map(OBJ, bytes(0x8000))
    cpu.map(0x800466FC, struct.pack('>I', OBJ))
    cpu.map(labels['Toggles.entry_announcer_mode'] + 4, struct.pack('>I', 2))
    if correction is not None:
        # Shadow one instruction in this CPU only. Never touch the ROM on disk.
        cpu.map(correction, bytes.fromhex('ac8809dc'))
    for obj, fp, kind, action, attr in (
        (OBJ, FP, fighter, GRAB_WAIT, ATTR), (VICTIM, PUFF, 10, CAPTURE_WAIT, V_ATTR)
    ):
        cpu.write(obj, 1000)
        cpu.write(obj + 0x84, fp)
        cpu.write(fp + 4, obj)
        cpu.write(fp + 8, kind)
        cpu.write(fp + 0x24, action)
        cpu.write(fp + 0x44, facing if obj == OBJ else -facing)
        cpu.write(fp + 0x9C8, attr)
        cpu.write(attr + 0x338, PARTS)
    cpu.write(OBJ + 4, VICTIM)
    # The A09 hold had bit 7 set. A zero fixture silently skips the
    # outgoing callback at the branch at 0x800E6F68.
    cpu.write(FP + 0x191, 0x80, 1)
    cpu.write(FP + 0x840, VICTIM)
    cpu.write(PUFF + 0x844, OBJ)
    cpu.write(FP + 0x8E8, PARTS + 0x400)
    cpu.write(FP + 0xB18, 32)
    cpu.write(FP + 0x1C2, 80 * direction * facing, 1)

    # Use the native action row, then the actual registered fighter hook.
    row = 0x80128DD8 + 20 * GRAB_WAIT
    cpu.r[16], cpu.r[17], cpu.r[24] = row, FP, image.word(row + 4)
    cpu.run(0x800E7A34, stop_at=0x800E7AA4)
    assert (cpu.read(FP + EXIT), cpu.read(FP + INPUT)) == (0, 0x80149FCC)
    cpu.write(STACK + 0x94, GRAB_WAIT)
    cpu.write(STACK + 0x50, GRAB_WAIT - 1)
    cpu.run(0x800E7AA4, stop_at=0x800E7AAC, limit=15000)
    return cpu


class ThrowCPU(Mips):
    """Observe SetStatus without replacing native dispatch or its prologue."""

    def ordinary(self, pc):
        if pc == 0x800E6F24:
            assert self.r[4] == OBJ and self.read(FP + 0x24) == GRAB_WAIT
            self.requests.append((hex(self.r[5]), hex(self.r[31])))
            if len(self.requests) == 2:
                assert self.r[29] == self.initial_sp - 0x120
                raise StopSelection
            self.initial_sp = self.r[29]
        super().ordinary(pc)
        if pc == 0x800E6F9C:
            assert self.read(FP + 0x24) == int(self.requests[0][0], 16)
            raise StopSelection


def select_throw(cpu):
    cpu.reads.clear()
    cpu.requests = []
    cpu.r[6] = FP
    cpu.write(STACK + 0x20, OBJ)
    try:
        cpu.run(0x800E19A8, stop_at=0x800E19C0, limit=20000)
    except StopSelection:
        assert FP + EXIT in cpu.reads and FP + INPUT in cpu.reads
        return cpu.requests
    raise AssertionError('No throw request from the native input dispatcher')


def correction_pc(image, labels, handler):
    # Only diagnose the specific store found in the four custom grab routines.
    scope, = [k[:-len('wait_interrupt_')] for k, v in labels.items()
              if v == handler and k.endswith('Grabs.wait_interrupt_')]
    start = labels[scope + 'on_action_changed_._wait']
    address, = [pc for pc in range(start, start + 32, 4) if image.word(pc) == 0xAC8809D8]
    return address


def probe(image, labels, fighter, correction=None):
    cases = {}
    slots = None
    for facing, side in ((1, 'right'), (-1, 'left')):
        for direction, throw in ((-1, 'back'), (1, 'forward')):
            cpu = fixture(image, labels, fighter, facing, direction, correction)
            current = cpu.read(FP + EXIT), cpu.read(FP + INPUT)
            assert slots is None or current == slots
            slots = current
            trace = select_throw(cpu)
            # Some native forward throws select private actions.
            assert int(trace[0][0], 16) in ((0xAA,) if direction < 0 else (0xA9, 0xE4, 0xE5))
            cases[side + '_' + throw] = trace
    return dict(exit=hex(slots[0]), input=hex(slots[1]), cases=cases,
                recursive=[key for key, trace in cases.items() if len(trace) > 1])

def audit(folder):
    build = json.loads((folder / 'build.json').read_bytes())
    boot_path = folder / 'boot.json'
    receipt = json.loads(boot_path.read_bytes()) if boot_path.exists() else build
    dma = int(receipt.get('boot_dma', {}).get('source', '0x02C00000'), 16)
    path, = folder.glob('*.z64')
    image = Capture(path, dma)
    sym = folder / 'symbols.log'
    rom_hash = sha256(image.data).hexdigest()
    sym_hash = sha256(sym.read_bytes()).hexdigest()
    assert rom_hash == build.get('rom_sha256', build.get('sha256')) == receipt['rom_sha256']
    assert sym_hash == receipt['symbols_sha256']
    labels = symbols(sym)
    output = (folder / 'output.log').read_text(errors='replace')
    names = {int(n, 16): name for name, n in re.findall(r'^(\w+) ID: 0x(\w+)', output, re.M)}
    slots = {}
    for fighter in range(compiled_fighter_count(labels)):
        key = f'0x{fighter:02X} ' + names.get(fighter, 'base')
        row = slots[key] = probe(image, labels, fighter)
        if row['recursive']:
            pc = correction_pc(image, labels, int(row['exit'], 16))
            control = probe(image, labels, fighter, pc)
            assert control['exit'] == '0x0' and control['input'] == row['exit']
            assert not control['recursive']
            assert all(control['cases'][k] == trace[:1] for k, trace in row['cases'].items())
            row.update(corrected_in_memory=hex(pc), control=control)
    failures = [key for key, row in slots.items() if row['recursive']]
    print(f'{folder}  {len(slots)} slots  re-entry {failures}', flush=True)
    return dict(rom_sha256=rom_hash, symbols_sha256=sym_hash, affected=failures, slots=slots)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folders', type=Path, nargs='+')
    parser.add_argument('--report', type=Path)
    parser.add_argument('--historical', action='store_true', help='allow known recursive builds')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Checks require Python assertions')
    results = {folder.as_posix(): audit(folder) for folder in args.folders}
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(results, indent=2) + '\n')
    if not args.historical and any(r['affected'] for r in results.values()):
        sys.exit('GrabWait re-entered SetStatus before the throw could begin')
