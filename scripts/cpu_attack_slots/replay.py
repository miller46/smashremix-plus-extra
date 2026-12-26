"""Replay the R51 Gym Leader Castle CPU fault from Jack's preserved Project64 RDRAM.

No emulator interaction. The comparison accepts only an otherwise identical R51
image. The Ryu case substitutes the fighter ID in the same captured position.
"""
from pathlib import Path
import hashlib
import json
import re
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tests.blitz_mips import Mips, MipsMemoryFault, STOP, symbols, float_word, word_float
from SSB import N64

CASE = ROOT / 'artifacts/crash-r51-20261226'
PARENT = ROOT / 'artifacts/polish-r51/candidate'
BASE = 0x80000000
KEN = 0x80270678
SP = 0x80043958
THREAD = 0x80040CE0
RNG = 0x8003B940
SELECT = 0x80132EC8
DELTA = 0x800855C0


def word(data, offset):
    return struct.unpack_from('>I', data, offset)[0]


class Capture:
    """A read outside the guest's 8 MiB must fault, even on the old image."""
    def block(self, address, size):
        raise ValueError(hex(address))


class Selector(Mips):
    # Only the positive truncating path used by the CPU input delay is supported.
    def ordinary(self, pc):
        code = self.read(pc, instruction=True)
        target, source = (code >> 16) & 31, (code >> 11) & 31
        if code & 0xFFE0FFFF == 0x4440F800:  # cfc1 FCSR, no conversion exceptions
            self.r[target] = 0
        elif code & 0xFFE0FFFF == 0x44C0F800:  # ctc1 FCSR
            assert self.r[target] in (0, 1)
        elif code & 0xFFE0003F == 0x46000024:  # cvt.w.s with rounding toward zero
            value = word_float(self.f[source])
            assert 0 <= value < 2**31
            self.f[(code >> 6) & 31] = int(value)
        elif code & 0xFFE0003F == 0x46000005:  # abs.s
            self.f[(code >> 6) & 31] = self.f[source] & 0x7FFFFFFF
        else:
            super().ordinary(pc)


def cos_zero(cpu):
    assert word_float(cpu.f[12]) == 0
    cpu.f[0] = float_word(1.0)


def compare(before, after, labels, ram):
    # Reconstruct every permitted byte change and reject any other ROM change.
    expected = bytearray(before)
    patches = {}
    def change(pc, physical, old, new):
        assert word(before, physical) == word(ram, pc - BASE)
        assert word(before, physical) & 0xFFFF == old
        expected[physical+3] = new
        patches[pc+3] = after[physical+3]

    for pc in (0x801337C0, 0x801338A0, 0x801339E0, 0x801339FC, 0x80133A0C,
               0x80133B1C, 0x80133E68):
        change(pc, pc-DELTA, 0xBC, 0xAC)
    for pc in (0x80133E50, 0x80133E60):
        change(pc, pc-DELTA, 0xB4, 0xA8)
    start = labels['AI.level_ten.weight_attack_options']
    end = labels['AI.level_ten.skip_repeated_input_check']
    for pc in range(start, end, 4):
        immediate = word(ram, pc-BASE) & 0xFFFF
        if immediate in (0xBC, 0xCC):
            change(pc, pc-0x80400000+0x4400000, immediate, immediate-16)
    # Nine edits are inside the CIC-6103 checksum region.
    struct.pack_into('>II', expected, 0x10, *N64(expected[:0x101000]).calccrc('6103'))
    assert len(patches) == 25 and expected == after
    return patches


def attack_tables(ram, labels, count):
    def get(a):
        assert BASE <= a < BASE + len(ram)
        return word(ram, a-BASE)
    pointers = {get(labels['Character.'+name+'.table'] + 4*i)
                for name in ('ai_behaviour', 'lv10_ai_behaviour') for i in range(count)}
    pointers.discard(0)
    tables = {}
    for ptr in pointers:
        a = ptr
        sizes = []
        for _ in range(2):  # ground, air
            n = 0
            while get(a) != 0xFFFFFFFF:
                cmd = get(a)
                assert cmd < 256 and BASE <= get(labels['AI.command_table']+4*cmd) < BASE+len(ram)
                n += 1
                assert n <= 24, (hex(ptr), n)
                a += 28
            sizes.append(n)
            a += 28
        tables[ptr] = sizes
    assert {k for k,v in tables.items() if max(v)>20} == {labels[n+'.CPU_ATTACKS'] for n in ('Ken','Ryu')}
    return {'tables': len(tables), 'max_ground': max(v[0] for v in tables.values()),
            'max_air': max(v[1] for v in tables.values())}


def replay(ram, labels, patches, fighter, level, seed_steps, *, wide=False):
    cpu = Selector(Capture())
    cpu.map(BASE, ram)
    for address, value in patches.items():
        cpu.write(address, value, 1)
    cpu.traps[0x80035CD0] = cos_zero
    # Restore the seed before range prediction, per-option weighting, choice
    # and input delay. The compiled RNG itself runs forward on every call.
    last = cpu.read(RNG)
    seed = last
    for _ in range(seed_steps):
        seed = ((seed - 0x269EC3) * pow(0x343FD, -1, 2**32)) & 0xFFFFFFFF
    cpu.write(RNG, seed)
    cpu.write(KEN+8, fighter)
    cpu.write(KEN+0x13, level, 1)
    if wide:
        # Exercise Ryu's 23rd option with a synthetic wider target.
        cpu.float_at(cpu.read(KEN+0x238)+0x260, 600.0)
    cpu.r[29] = SP + 0x1B8
    # Clear both arrays and other locals so no saved choices can leak in.
    for address in range(SP, cpu.r[29], 4):
        cpu.write(address, 0)
    cpu.writes.clear()
    result = dict(fighter=hex(fighter), level=level, fixed=bool(patches), seed=hex(seed),
                  wider_target=wide)
    try:
        cpu.run(SELECT, a0=KEN, limit=100000)
    except MipsMemoryFault as fault:
        assert not patches and fault.pc == 0x80132740
        assert cpu.r[29] == 0x80043940
        if fighter == 0x5D and level == 10:
            assert cpu.read(THREAD+0x11C) == fault.pc
            assert cpu.read(THREAD+0x124) == fault.address == 0x7E60E604
            assert cpu.r[5] == cpu.read(THREAD+0x44) == 0x3F82B941
            assert cpu.r[17] == 22 and cpu.r[18] == labels['Ken.CPU_ATTACKS'] + 22*28
            assert cpu.f[20] == cpu.read(THREAD+0x184)
            assert all(cpu.read(a) == word(ram, a-BASE) for a in range(SP+0xBC, SP+0x164, 4))
        result.update(pc=hex(fault.pc), address=hex(fault.address), command=hex(cpu.r[5]))
    else:
        assert cpu.pc == STOP and cpu.r[29] == SP + 0x1B8
        cmd = cpu.read(KEN+0x1CE, 1)
        dispatched = cpu.read(KEN+0x1D4)
        assert dispatched == cpu.read(labels['AI.command_table']+4*cmd)
        assert 0x80000000 <= dispatched < 0x80800000
        result.update(command=hex(cmd), routine=hex(dispatched))
    # The level 9 alternate seed moves the draw to the second entry.
    assert cpu.read(RNG) == (0xFABF1E05 if seed_steps == 5 else last)
    if patches:
        # These positions admit at least 21 entries. The first two commands
        # used to hold cumulative floats instead of input IDs.
        table = cpu.read(labels['Character.ai_behaviour.table']+4*fighter)
        assert cpu.read(SP+0x10C) == cpu.read(table)
        assert cpu.read(SP+0x110) == cpu.read(table+28)
        if level == 10:
            assert result['command'] == '0xd'
        if seed_steps == 5:
            assert cmd == cpu.read(table+28)
        if wide:
            assert all(cpu.read(SP+0x10C+4*i) == cpu.read(table+28*i) for i in range(23))
    return result


def main():
    assert __debug__
    ram = (CASE/'dfe40000.ram').read_bytes()
    assert hashlib.sha256(ram).hexdigest() == '3377cb7a0a03c94e9ccedd92f8802d88f1a540c87588709b61d0d207f51e08bf'
    parent = json.loads((PARENT/'build.json').read_text())
    before = (PARENT/'ssb64asm_extra.z64').read_bytes()
    assert hashlib.sha256(before).hexdigest() == parent['rom_sha256'] == 'c9ef32a79efce6a32b0357d88b1b73e6bbcb5d612993d06eccc4a363e4b8df26'
    labels = symbols(PARENT/'symbols.log')
    path = CASE/'candidate'
    # Each additional patch_start/end changes bass's later macro serials.
    # All symbol addresses and names apart from generated suffixes must match.
    def normalized(p):
        return re.sub(r'__\d+$', '__', p.read_text(), flags=re.MULTILINE)
    assert normalized(path/'symbols.log') == normalized(PARENT/'symbols.log')
    after = (path/'EXTRA35-R51K-CPU-TEST-SRAM96.z64').read_bytes()
    changes = compare(before, after, labels, ram)
    counts = attack_tables(ram, labels, 132)
    rows = []
    for name in ('KEN', 'RYU'):
        fighter = int(parent['packages'][name],16)
        cases = [(10,25),(9,3),(9,5)]
        if name == 'RYU':
            cases.append((10,26))
        for level, steps in cases:
            old = replay(ram, labels, {}, fighter, level, steps, wide=steps==26)
            new = replay(ram, labels, changes, fighter, level, steps, wide=steps==26)
            assert ('address' in old) == (steps != 3)
            if steps == 3:
                assert old['routine'] == new['routine']
            rows.extend([old,new])
    report = dict(rom=hashlib.sha256(after).hexdigest(), instruction_bytes_changed=len(changes),
                  header_bytes_changed=sum(a!=b for a,b in zip(before[:24],after[:24])),
                  capacity=24, **counts, cases=rows)
    (path/'replay.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__ == '__main__':
    main()
