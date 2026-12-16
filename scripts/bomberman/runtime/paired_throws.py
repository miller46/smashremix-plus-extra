"""Observe the paired native hold, throw and release without changing either fighter."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / 'scripts/ssb64_model')]
import model_files
from scripts.bomberman import probe_native_capture_hold_v1 as battle
from scripts.bomberman.render_preview import AttachedSprites

R15 = '8bc0689d9119728b090968c0819cf4af9d2402abd4b2983e7716f9171ef41140'
CONTROL = {
    'forward': 'e0e53d760770d58cedb584fee4aa18c5284db3b8e56a647fc79a5737ddc022e6',
    'backward': '53db5fdfb05bb602da5ee665c5fbb47927abd494f9595b0bac105ad369c51856',
}


def pose(cpu, fp):
    actor = cpu.read(fp + 4)
    top = cpu.read(actor + 0x74)
    matrices = {}

    def vector(address):
        return np.array([cpu.float_at(address + 4*i) for i in range(3)])

    def world(node):
        if node not in matrices:
            if cpu.read(node + 4) != actor:
                raise ValueError('A pose node belongs to another fighter')
            local = np.eye(4)
            local[:3, 3] = vector(node + 0x1C)
            local[:3, :3] = model_files.rot_zyx(*vector(node + 0x30)) * vector(node + 0x40)
            parent = cpu.read(node + 0x14)
            matrices[node] = local if node == top else world(parent) @ local
        return matrices[node]

    joints = {}
    for index in range(32):
        node = cpu.read(fp + 0x8E8 + 4*index)
        if node and cpu.read(node + 4) == actor:
            joints[index] = world(node)[:3].tolist()
    return dict(status=cpu.read(fp + 0x24), clock=cpu.float_at(actor + 0x78),
                top=world(top)[:3].tolist(), joints=joints)


class PairedCpu(battle.Cpu):
    def run(self, entry, *args, **kwargs):
        result = super().run(entry, *args, **kwargs)
        capture = getattr(self, 'capture', None)
        if entry == 0x8000A5E4 and capture and self.read(capture['owner_FP'] + 0x840):
            frame = dict(tick=capture['tick'], owner=pose(self, capture['owner_FP']),
                         target=pose(self, capture['target_FP']))
            capture.setdefault('paired_frames', []).append(frame)
        return result


def measure(path, direction, expected_rom, centers):
    raw = path.read_bytes()
    receipt_sha = hashlib.sha256(raw).hexdigest()
    trace = json.loads(raw)
    if (not trace['passed'] or trace['rom_sha256'] != expected_rom
            or not trace['native_capture_hold']['passed'] or not trace['native_throw']['passed']
            or trace['native_throw']['direction'] != direction):
        raise ValueError(f'Incomplete paired native receipt in {path}')
    paired = trace['capture']['paired_frames']
    if expected_rom == R15:
        # The receipt also contains elapsed wall time. Pin the actual paired
        # observations so a fresh R15 run can recreate the baseline.
        key = json.dumps(paired, sort_keys=True).encode()
        if hashlib.sha256(key).hexdigest() != CONTROL[direction]:
            raise ValueError('The R15 native DK comparison changed')

    def point(actor, joint, offset=(0, 0, 0)):
        return np.array(actor['joints'][str(joint)]) @ np.r_[offset, 1.]

    def body(row):
        owner = row['owner']
        origin = np.array(owner['top'])[:, 3]
        gloves = [point(owner, joint, offset) - origin for joint, offset in centers.items()]
        # TopN can be hundreds of units away from the posed actor. Game slot
        # four is the actual first body node, after native throw translation.
        return dict(clock=owner['clock'], body=(point(row['target'], 4) - origin).tolist(),
                    pivot=(point(owner, 28) - origin).tolist(), gloves=np.array(gloves).tolist(),
                    victim_forward=float(row['target']['top'][0][2]))

    held = [body(row) for row in paired if row['owner']['status'] == 0xA8]
    status = 0xA9 if direction == 'forward' else 0xAA
    action = [body(row) for row in paired if row['owner']['status'] == status]
    throw = trace['native_throw']
    if len(held) < 3 or [row['clock'] for row in action] != list(range(1, throw['source_clock'])):
        raise ValueError(f'Incomplete native hold or {direction} throw')
    gloves = np.array([held[-1]['gloves']] + [row['gloves'] for row in action])
    travel = np.linalg.norm(np.diff(gloves, axis=0), axis=2).sum(axis=0)
    final = throw['frames'][-1]
    owner_x, target_x = [struct.unpack('>3f', bytes.fromhex(final[key]['position']))[0]
                         for key in ('owner', 'target')]
    return dict(receipt_SHA256=receipt_sha, held=held, throw=action,
                glove_path_lengths=travel.tolist(), damage=throw['actual_percent_damage'],
                release=throw['source_clock'], final_separation=target_x - owner_x)


def compare(before, after, direction):
    if any(before[field] != after[field] for field in ('damage', 'release')):
        raise ValueError(f'{direction} release changed')
    if (before['held'][-1]['body'][0] >= 0
            or any(row['body'][0] <= 0 or row['victim_forward'] >= 0 for row in after['held'])):
        raise ValueError('Expected the R15 rearward displacement and a front-facing pair in the revision')
    if np.mean(after['glove_path_lengths']) <= np.mean(before['glove_path_lengths']):
        raise ValueError(f'{direction} throw lost hand travel')
    sign = 1 if direction == 'forward' else -1
    if after['final_separation'] * sign <= 0:
        raise ValueError(f'Opponent finished on the wrong side after throwing {direction}')


def summarize(capture, baseline, output):
    rom = battle.sha(capture / 'ssb64asm_extra.z64')
    # Both ROMs use the same character-attached glove sprites.
    centers = {joint + 4: center for joint, center, _ in AttachedSprites(capture / 'inputs', None).parts
               if joint in (6, 12)}
    if set(centers) != {10, 16}:
        raise ValueError('Missing a glove center')
    report = dict(rom_sha256=rom, baseline_rom_sha256=R15,
                  units='native stage coordinates relative to the facing-right captor',
                  scope='Two native fighters. Post-update joints, release, damage and separation. No GPU.')
    for direction in CONTROL:
        after = measure(output / direction / 'actor.json', direction, rom, centers)
        if rom == R15:
            report[direction] = dict(R15=after)
            continue
        before = measure(baseline / direction / 'actor.json', direction, R15, centers)
        compare(before, after, direction)
        report[direction] = dict(R15=before, candidate=after)
    report['passed'] = True
    (output / 'summary.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--baseline', type=Path, help='Omit only when generating the paired R15 control')
    args = parser.parse_args()
    if not args.baseline and battle.sha(args.capture / 'ssb64asm_extra.z64') != R15:
        parser.error('Supply --baseline with the R15 forward and backward actor receipts')
    for direction in ('forward', 'backward'):
        folder = args.output / direction
        original = battle.Cpu, battle.FILES.Mips, sys.argv
        try:
            battle.Cpu = PairedCpu
            sys.argv = [battle.__file__, '--capture', str(args.capture), '--output', str(folder),
                        '--target-x-offset', '160', '--throw-direction', direction]
            battle.main()
        finally:
            battle.Cpu, battle.FILES.Mips, sys.argv = original
    summarize(args.capture, args.baseline, args.output)


if __name__ == '__main__':
    main()
