"""R44 four-player native grab and throw check on Dream Land.

Start fresh for both rightward launches, with the grabber on either side
of Jigglypuff. Stop short of graphics and device I/O.
"""
import json
import math
from pathlib import Path
import sys
import os
import time
import hashlib

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tests')]
from tests.blitz_mips import symbols, signed
from scripts.bomberman.probe_native_source_throw_v1 import Cpu, InitRom
from scripts.bomberman.runtime.verify_native_heap import relocation_size
from scripts.skellington.probe_native_hill_battle_v1 import MAPPED, module

START = time.monotonic()


def log(*args):
    print(round(time.monotonic() - START, 1), *args, flush=True)


def prepare(folder, fighter, opponent, separation, facing):
    receipt = json.loads((folder / 'build.json').read_bytes())
    rom = InitRom(folder / 'ssb64asm_extra.z64')
    assert hashlib.sha256(rom.data).hexdigest() == receipt['rom_sha256']
    assert hashlib.sha256((folder / 'symbols.log').read_bytes()).hexdigest() == receipt['symbols_sha256']
    labels = symbols(folder / 'symbols.log')
    own = rom.fighter_id(labels['Character.' + fighter.upper() + '_character_struct'])
    assert own == int(receipt['packages'][fighter.upper()], 16)
    roster = (own, opponent, 0, 8)  # P3 Mario, P4 Kirby
    files_module = module(ROOT / 'tests/css_native_files.py', '_throw_pair_files')
    files_module.Mips = Cpu
    files = files_module.NativePreviewFiles(rom, labels, screen=0x16, status_count=120, force_count=7)
    q = files.cpu
    log('ROM', fighter, hex(own), hex(opponent), receipt['rom_sha256'])
    q.map(0x800C7840, rom.data[0x800C7840 - 0x80084620:0x800D62E0 - 0x80084620])
    q.map(0x800D6FE0, rom.data[0x800D6FE0 - 0x80084800:0x80116000 - 0x80084800])
    q.map(0x803903E0, rom.data[0x803903E0 - 0x80288A20:0x803929D0 - 0x80288A20])
    for begin, end in MAPPED:
        q.map(begin, rom.block(begin, end - begin))
    for i in range(files.fighter_count):
        data = q.read(0x80116E10 + 4 * i)
        menu, count = q.read(data + 0x68), q.read(data + 0x70)
        for at, size in ((count, 4), (menu, None)):
            if 0x80390000 <= at < 0x80400000:
                off = at - 0x80288A20
                q.map(at, rom.data[off:off + (size or q.read(count) * 12)])

    def run(pc, arg=None, b=0, c=0, d=0, stop=None):
        assert pc not in q.traps and q.read(pc, instruction=True) == rom.word(pc)
        q.r[5:8] = [b, c, d]
        try:
            q.run(pc, a0=arg, stop_at=stop, limit=30000000)
        except Exception:
            log('failure', hex(pc), hex(q.pc), 'ra', hex(q.r[31]))
            raise
        if stop:
            assert q.pc == stop
        return q.r[2]

    def zero(cpu):
        data, off = cpu.region(cpu.r[4], cpu.r[5])
        data[off:off + cpu.r[5]] = bytes(cpu.r[5])

    def sizing(cpu):
        fid = cpu.r[4]
        if fid not in sizes:
            sizes[fid] = relocation_size(files.table, fid)
        cpu.r[2] = sizes[fid]

    q.map(0x81000000, bytes(0x10000))
    # Scene initialization copies the full 0x1F0-byte battle settings to its stack.
    q.map(0x81300000, bytes(0x2000))
    q.traps.pop(0x80009968)
    q.traps[0x800315B0] = zero
    for index, offset in ((2, 0x44), (10, 0x58), (20, 0x74), (23, 0x7C), (26, 0x84)):
        q.write(0x81008000 + index * 4, rom.word(0x8018E3F4 + offset))
    run(0x8000A6E0, 0x81008000)
    sizes = {}
    q.traps[0x800CDBD0] = sizing
    run(0x800D6FE0)
    q.traps.pop(0x800CDBD0)
    log('native fighter sizing', len(sizes))
    for i, value in enumerate([files.table_start, files.table_count, 0, 0, 0x803A1000, 120, 0x803A2000, 7]):
        q.write(0x81009000 + 4 * i, value)
    run(0x800CDF78, 0x81009000)
    q.traps.pop(0x801159F8)
    q.traps.pop(0x801159B0)
    run(0x80115890)
    run(0x800D7194, 2, len(roster))
    run(0x800A19E0, stop=0x800D6FE0)
    match = 0x800A4D08
    for off, value in ((1, 6), (2, 0), (4, len(roster)), (5, 0)):
        q.write(match + off, value, 1)
    for port, kind in enumerate(roster):
        row = match + 0x20 + port * 0x74
        for off, value in ((2, 0), (3, kind), (4, port), (5, port), (11, q.read(match + 7, 1))):
            q.write(row + off, value, 1)
    q.write(0x800A4ADF, 6, 1)
    q.write(0x800A4AD0, 0x16, 1)
    q.r[29] = 0x81301000
    run(0x8018E190, stop=0x80007024)
    q.r[29] = 0x81301000
    assert q.read(0x800A50E8) == match and q.read(match + 1, 1) == 6
    log('VS scene')
    run(0x800EC130)
    run(0x800FC284)
    run(0x8010E598, 10, 10, 310, 230)
    run(0x8010DB00)
    assert q.read(0x80131460)
    for entry in (0x8016DEA0, 0x80105600, 0x801654B0, 0x800FD300):
        run(entry)
    q.traps[0x800043C0] = lambda cpu: None
    q.traps[0x800269C0] = lambda cpu: cpu.r.__setitem__(2, 0)
    run(0x801156E4)
    run(0x801653E0)
    log('stage, camera and effects')
    origin = 0x81005000
    run(0x800FAF64, 0, origin)
    actors = []
    # The four-player map origin can be at X=0. Give every port its own
    # starting position so the grab cannot take a spectator at spawn.
    positions = (-200, -200 + separation * facing, -1500, 1500)
    for port, kind in enumerate(roster):
        scene = match + 0x20 + 0x74 * port
        run(0x800D786C, kind)
        anim = run(0x800D78B4, kind)
        desc = 0x81004000 + port * 0x100
        for i, byte in enumerate(rom.block(0x80116DD0, 0x40)):
            q.write(desc + i, byte, 1)
        q.write(desc, kind)
        for i in range(12):
            q.write(desc + 4 + i, q.read(origin + i, 1), 1)
        q.float_at(desc + 4, positions[port])
        q.write(desc + 0x10, (facing, -facing, 1, -1)[port])
        for off, value in ((0x14, port), (0x15, port), (0x1B, q.read(scene + 11, 1)),
                           (0x1F, q.read(desc + 0x1F, 1) | 0x80)):
            q.write(desc + off, value, 1)
        q.write(desc + 0x28, 0)
        q.write(desc + 0x2C, 0x80045228 + 10 * port)
        q.write(desc + 0x38, anim)
        gobj = run(0x800D7F3C, desc)
        fp = q.read(gobj + 0x84)
        assert q.read(fp + 8) == kind and q.read(fp + 0xD, 1) == port
        run(0x800E7C4C, port, gobj)
        assert q.read(scene + 0x58) == gobj
        actors.append((gobj, fp))
        log('P', port + 1, hex(fp))
    assert len({fp for _, fp in actors}) == len(roster)
    assert q.read(match + 4, 1) == len(roster)
    return q, run, actors, receipt['rom_sha256']

def play(folder, fighter, opponent, separation, direction, *, jump_at=None):
    facing = 1 if direction == 'forward' else -1
    action = 0xA9 if facing == 1 else 0xAA
    q, run, actors, sha = prepare(folder, fighter, opponent, separation, facing)
    (obj, owner), (victim, target) = actors[:2]
    joints = [q.read(owner + 0x8E8 + 4 * i) for i in range(4, 29)]
    assert len(set(joints)) == 25 and all(joints)

    def check_pose():
        for i, node in enumerate(joints, 4):
            assert q.read(owner + 0x8E8 + i * 4) == node and q.read(node + 4) == obj
            for off in (0x30, 0x34, 0x38, 0x1C, 0x20, 0x24, 0x40, 0x44, 0x48):
                assert math.isfinite(q.float_at(node + off)), (i, hex(off))


    def state():
        return [dict(action=hex(q.read(fp + 0x24)), percent=q.read(fp + 0x2C),
                     x=round(q.float_at(q.read(g + 0x74) + 0x1C), 2), y=round(q.float_at(q.read(g + 0x74) + 0x20), 2),
                     catch=q.read(fp + 0x840), held=q.read(fp + 0x844), air=q.read(fp + 0x14C))
                for g, fp in actors]

    def step():
        run(0x8000A5E4)
        assert all(q.read(g + 0x84) == fp for g, fp in actors)
        check_pose()
        return state()

    for tick in range(30):
        frame = step()
        if tick >= 2 and all(not f['air'] for f in frame[:2]):
            break
    else:
        raise AssertionError(frame)
    log('settled', frame[:2])
    # Start play for all four ports, as the match countdown would.
    for g, fp in actors:
        flags = q.read(fp + 0x18C)
        run(0x800E7F68, g)
        assert q.read(fp + 0x18C) == flags & ~2
    run(0x80149BA8, obj)
    assert q.read(owner + 0x24) == 0xA6
    for tick in range(45):
        if jump_at is not None:
            q.write(0x80045228 + 10, 8 if jump_at <= tick < jump_at + 6 else 0, 2)
        frame = step()
        if q.read(owner + 0x840) not in (0, victim):
            raise AssertionError(('wrong grab partner', frame))
        if tick % 5 == 0 or q.read(owner + 0x294):
            log('catch', tick, frame[:2])
        if q.read(owner + 0x24) == 0xA:
            raise AssertionError(('missed grab', frame))
        if q.read(owner + 0x24) == 0xA8 and q.read(target + 0x24) == 0xAC:
            break
    else:
        raise AssertionError(('no hold', frame))
    assert q.read(owner + 0x840) == victim and q.read(target + 0x844) == obj
    flags = q.read(owner + 0x191, 1)
    log('native hold', frame[:2], hex(flags))
    assert signed(q.read(owner + 0x44)) == facing
    hold = state()
    events = []

    def observe(pc):
        if pc in (0x8014AFD0, 0x800EA248, 0x800E6F24):
            events.append([tick, hex(pc), hex(q.r[4]), hex(q.r[5])])

    q.native_entry_observer = observe
    tick = 0
    q.write(0x80045230, 80, 1)
    frames = [step()]
    q.write(0x80045230, 0, 1)
    assert q.read(owner + 0x24) == action, frames
    log(direction, frames[-1][:2])
    for tick in range(1, 101):
        frames.append(step())
        if tick % 10 == 0:
            log(direction, tick, [(p['action'], p['percent'], p['x']) for p in frames[-1][:2]])
        if q.read(owner + 0x24) == 10 and q.read(target + 0x24) in (10, 0x1A, 0x39):
            break
    else:
        raise AssertionError(('no recovery', frames[-1]))
    log(direction, 'after launch', frames[-1][:2], events[-8:])
    assert sum(pc == '0x8014afd0' for _, pc, _, _ in events) == 1
    assert sum(pc == '0x800ea248' and arg == hex(target) for _, pc, arg, _ in events) == 1
    assert all(q.read(fp + off) == 0 for _, fp in actors for off in (0x840, 0x844))
    assert q.read(owner + 0x184) == 0 and q.read(target + 0x2C) > 0
    if fighter == 'Skellington':
        assert q.read(target + 0x2C) == 10
    # Puff can be offstage in Tumble. Exercise player control with a
    # C-Up press on both ports instead of relying on an unassisted landing.
    inputs = []
    for port in (0, 1):
        q.write(0x80045228 + port * 10, 8, 2)
    for _ in range(12):
        tick += 1
        inputs.append(step())
        previous = inputs[-2] if len(inputs) > 1 else frames[-1]
        if all(p['air'] and p['y'] > old['y'] for p, old in zip(inputs[-1][:2], previous[:2])):
            break
    else:
        raise AssertionError(('jump input', inputs[-1]))
    for port in (0, 1):
        q.write(0x80045228 + port * 10, 0, 2)
    inputs.append(step())
    assert all(p['air'] and p['action'] not in ('0x39', '0x1a', '0xa') for p in inputs[-1][:2]), inputs[-1]
    log(direction, 'both accepted jump', inputs[-1])
    release, = [t for t, pc, _, _ in events if pc == '0x8014afd0']
    # Compare after hitlag and the launch. Early hitlag can keep X unchanged.
    assert frames[-1][1]['x'] > frames[release][1]['x']
    assert sum(pc == '0x800e6f24' and arg == hex(obj) and value in ('0xa9', '0xaa')
               for _, pc, arg, value in events) == 1
    assert all(row[i]['percent'] == 0 for row in frames for i in (0, 2, 3))
    return dict(rom=sha, actor=fighter, opponent=opponent, roster=[q.read(fp + 8) for _, fp in actors],
                facing=facing, direction=direction, hold=hold, release=release, events=events,
                opponent_jump_tick=jump_at, hold_flags=hex(flags),
                frames=frames, movement=inputs, passed=True)


def verify(folder, fighter, opponent=10, separation=120):
    results = {}
    for direction in ('forward', 'back'):
        result = play(folder, fighter, opponent, separation, direction)
        results[direction] = result
        (folder / (fighter + '-' + direction + '.json')).write_text(json.dumps(result, indent=2))
    assert results['forward']['rom'] == results['back']['rom']
    summary = dict(rom=results['back']['rom'], actor=fighter, throws=results, passed=True)
    (folder / (fighter + '-throws.json')).write_text(json.dumps(summary, indent=2))
    log('passed', fighter)


if __name__ == '__main__':
    if not __debug__ or os.environ.get('BLITZ_HEAVY_LOCK_HELD') != '1':
        sys.exit('Run through heavy_resource.py with assertions enabled')
    verify(Path(sys.argv[1]), sys.argv[2], *(int(x, 0) for x in sys.argv[3:]))
