"""Drive the native crouch and five aerial attacks and measure their rendered parts at contact."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / 'scripts/ssb64_model')]
import figatree
from scripts.bomberman import probe_native_run_stop_v1 as battle
from scripts.bomberman.runtime.smash_reach import geometry
from scripts.build_bomberman_motion29 import AERIALS, R14
from tests.blitz_mips import signed

CROUCH = {'CROUCH_DOWN': 0x1C, 'CROUCH': 0x1D, 'CROUCH_UP': 0x1E}
AERIAL = {'NAIR': (0xD1, 9, 0, 0), 'FAIR': (0xD2, 12, 65, 0), 'BAIR': (0xD3, 10, -65, 0),
          'UAIR': (0xD4, 10, 0, 65), 'DAIR': (0xD5, 13, 0, -65)}


def collect(cpu, rom, labels, files, actor, fp, run, report, *, uppercut=False, arena=False):
    fighter = labels['Character.BOMBERMAN_character_struct']
    model, clouds = geometry(*(files.table[rom.word(fighter+i)] for i in (0, 12, 0x18)), glove_joints=(6, 12))
    top, pad, scratch = cpu.read(actor+0x74), 0x80045228, 0x81005600
    result = report['aerial_crouch'] = dict(clips={}, crouch=[], attacks={})
    actions = {**CROUCH, **{slot: spec[0] for slot, spec in AERIAL.items()}}
    for slot, status in actions.items():
        index = rom.word(0x80128DD8+status*20) >> 22
        row = rom.word(fighter+0x64)+index*12
        fid, moveset, flags = [rom.word(row+i) for i in (0, 4, 8)]
        raw = bytes(files.table[fid].extract('data'))
        motion = figatree.load(model, raw, flags=flags)
        command = slot if slot in AERIAL else 'quiet'
        if (motion['note'] or flags != 1 or moveset != labels['Bomberman.BombermanMoves.'+command]
                or bool(motion['loop']) != (slot == 'CROUCH')):
            raise ValueError(f'{slot} has an invalid motion or command descriptor')
        result['clips'][slot] = dict(status=status, File=fid, frames=motion['frames'], loop=motion['loop'],
                                     packed_SHA256=hashlib.sha256(raw).hexdigest())

    def status():
        return cpu.read(fp+0x24)

    def tick(x=0, y=0, button=0):
        cpu.write(pad, button, 2)
        cpu.write(pad+2, button, 2)
        cpu.write(pad+8, x & 255, 1)
        cpu.write(pad+9, y & 255, 1)
        run(0x8000A5E4, limit=12000000)

    def point(node, xyz):
        for i, value in enumerate(xyz):
            cpu.float_at(scratch+4*i, float(value))
        run(0x800EDF24, node, scratch)
        return np.array([cpu.float_at(scratch+4*i) for i in range(3)])

    def shape(joint):
        node = cpu.read(fp+0x8E8+4*joint)
        if not node:
            raise ValueError(f'No rendered joint {joint}')
        origin = point(node, (0, 0, 0))
        basis = np.column_stack([(point(node, axis)-origin)/64 for axis in np.eye(3)*64])
        return clouds[joint] @ basis.T + origin

    def position():
        return np.array([cpu.float_at(top+0x1C+4*i) for i in range(3)])

    def height():
        root = position()
        # FTStruct.coll_data starts at 0x78. The map collision solver stores
        # the last contact point and the floor's unit normal at +68/+80.
        normal = np.array([cpu.float_at(fp+0xF8+4*i) for i in range(3)])
        floor = np.array([cpu.float_at(fp+0xE0+4*i) for i in range(3)])
        right, left = shape(22)-floor, shape(27)-floor
        if normal[1] <= 0 or abs(np.linalg.norm(normal)-1) > .001:
            raise ValueError(f'Unrecognized native grounded floor normal {normal.tolist()}')
        return dict(status=status(), tick=cpu.float_at(actor+0x78), airborne=cpu.read(fp+0x14C),
                    helmet_top=float(max(shape(12)[:,1])-root[1]), ground_line_id=cpu.read(fp+0xEC),
                    ground_normal=normal.tolist(), floor_contact=floor.tolist(),
                    grounded_root_plane_distance=float((root-floor)@normal),
                    right_sole=float(min(right@normal)), left_sole=float(min(left@normal)))

    if status() != 0x0A:
        raise ValueError('Native crouch requires a grounded Wait')
    # The default spawn is on a pass-through platform. A fast down there
    # deliberately enters Pass. Use that input to obtain an ordinary natural
    # landing on a solid floor before measuring a held crouch or its feet.
    setup = result['solid_floor_setup'] = []
    for _ in range(4):
        flags = cpu.read(fp+0xF4)
        if not flags & 0x4000:
            break
        transfer = dict(floor_line=cpu.read(fp+0xEC), floor_flags=flags, route=[])
        setup.append(transfer)
        for i in range(80):
            tick(y=-72 if 0x21 not in transfer['route'] else 0)
            if not transfer['route'] or transfer['route'][-1] != status():
                transfer['route'].append(status())
            if 0x21 in transfer['route'] and status() == 0x0A and not cpu.read(fp+0x14C):
                break
        if 0x21 not in transfer['route'] or status() != 0x0A:
            raise ValueError(f'Native pass-through and landing control failed: {transfer}')
    if cpu.read(fp+0xF4) & 0x4000 or not setup:
        raise ValueError('The matched stage did not provide its solid-floor crouch control')
    result['stand'] = height()
    if abs(result['stand']['grounded_root_plane_distance']) > 1:
        raise ValueError('The normal stage landing did not publish a usable floor-plane point')
    rows = result['crouch']
    held_ticks = 0
    if rom.word(0x80143118) != 0x804E01C3 or rom.word(0x80143120) != 0x29C1FFCA:
        raise ValueError('The expected native crouch predicate changed')
    for _ in range(3):
        tick(y=-72)
        result['down_input'] = dict(device=signed(cpu.read(pad+9,1),8), consumed=signed(cpu.read(fp+0x1C3,1),8),
                                    threshold=-55, status=status())
        if status() != 0x0A:
            break
    if status() != 0x1C or result['down_input']['consumed'] > -55:
        raise ValueError(f'Raw down did not enter crouch: {result["down_input"]}')
    print(f'Native down input entered crouch: {result["down_input"]}', flush=True)
    rows.append(height())
    for _ in range(result['clips']['CROUCH_DOWN']['frames']+result['clips']['CROUCH']['frames']+8):
        tick(y=-72)
        if status() not in (0x1C,0x1D):
            raise ValueError(f'The held crouch left the solid floor: {status():#x}')
        rows.append(height())
        if status() == 0x1D:
            held_ticks += 1
            if held_ticks >= result['clips']['CROUCH']['frames']+1:
                break
    for _ in range(35):
        tick()
        rows.append(height())
        if status() == 0x0A:
            break
    route = [row['status'] for i,row in enumerate(rows) if not i or row['status'] != rows[i-1]['status']]
    if (route != [0x1C, 0x1D, 0x1E, 0x0A] or held_ticks < result['clips']['CROUCH']['frames']+1
            or any(row['airborne'] for row in rows)):
        raise ValueError(f'Stick down, hold, release failed to reach the crouch route: {route}')
    print('Verified grounded crouch route', flush=True)

    for facing in (1, -1):
        if signed(cpu.read(fp+0x44)) != facing:
            for _ in range(30):
                tick(x=facing*40)
                if signed(cpu.read(fp+0x44)) == facing:
                    break
            for _ in range(40):
                tick()
                if status() == 0x0A:
                    break
        if arena:
            from scripts.bomberman.runtime.check_arena import check_idle
            check_idle(cpu, actor, fp, facing, tick, point, report, run, labels)
        for slot, (target, first, x, y) in AERIAL.items():
            if uppercut and slot != 'UAIR':
                continue
            if status() != 0x0A or signed(cpu.read(fp+0x44)) != facing:
                raise ValueError('Expected the facing-matched grounded Wait before a jump')
            for _ in range(25):
                tick(button=0x0008)
                if cpu.read(fp+0x14C) and cpu.float_at(fp+0x4C) > 0:
                    break
            entry = status()
            tick(facing*x, y, 0x8000)
            if status() != target:
                raise ValueError(f'{slot}/{facing} aerial A selected {status():#x} from {entry:#x}')
            attack = result['attacks'].setdefault(slot, {})[str(facing)] = dict(
                raw_pad=[facing*x, y, 0x8000], jump_status=entry, status=target, contacts=[], exit_route=[])
            for _ in range(result['clips'][slot]['frames']+5):
                if status() != target:
                    break
                if not cpu.read(fp+0x14C) or signed(cpu.read(fp+0x44)) != facing:
                    raise ValueError('An active aerial lost its airborne facing')
                for i in range(4):
                    hit = fp+0x294+0xC4*i
                    if not cpu.read(hit):
                        continue
                    joint, node = cpu.read(hit+8), cpu.read(hit+0x14)
                    if joint not in clouds or node != cpu.read(fp+0x8E8+4*joint):
                        raise ValueError(f'{slot} uses unmeasured collision joint {joint}')
                    offset = [cpu.float_at(hit+0x18+4*j) for j in range(3)]
                    center = point(node, offset)
                    root = position()
                    rel = (center-root) * [facing, 1, facing]
                    visual = {}
                    if slot == 'UAIR':
                        visual['helmet_top_relative'] = float(max(shape(12)[:,1])-root[1])
                    elif slot == 'DAIR':
                        visual['other_sole_relative'] = float(min(shape(27)[:,1])-root[1])
                    attack['contacts'].append(dict(id=i, tick=cpu.float_at(actor+0x78), joint=joint,
                        offset=offset, radius=cpu.float_at(hit+0x24), damage=cpu.read(hit+0xC),
                        center_relative=rel.tolist(), nearest_visible=float(min(np.linalg.norm(shape(joint)-center, axis=1))),
                        **visual))
                tick()
            for _ in range(120):
                if not attack['exit_route'] or attack['exit_route'][-1] != status():
                    attack['exit_route'].append(status())
                if status() == 0x0A:
                    break
                tick()
            ticks = sorted({r['tick'] for r in attack['contacts']})
            natural = {0x1A, 0x1B, 0x1F, 0x20, target+5, 0x0A}
            duration = 12 if uppercut else 5
            if (ticks != list(range(first, first+duration)) or len(attack['contacts']) != duration or status() != 0x0A or
                    any(s not in natural for s in attack['exit_route'])):
                raise ValueError(f'{slot}/{facing} expected {duration} native contact ticks and Wait, got {ticks}, {attack["exit_route"]}')
            if uppercut:
                if any(row['joint'] != 10 or row['radius'] != 74 or row['damage'] != 8 or
                       row['offset'] != [3,0,-1] or row['nearest_visible'] > 74 or
                       row['center_relative'][1] + row['radius'] <= row['helmet_top_relative']
                       for row in attack['contacts']):
                    raise ValueError(f'Incorrect upward contact at facing {facing}')
            print(f'{slot} {facing:+} native contacts {ticks} and exit {attack["exit_route"]}', flush=True)


def compare(before, after):
    old, new = before['aerial_crouch'], after['aerial_crouch']
    if not before['passed'] or before['rom_sha256'] != R14 or before['schema'] != after['schema']:
        raise ValueError('Expected the qualified R14 performance control')
    for slot, clip in new['clips'].items():
        prior = old['clips'][slot]
        if (any(clip[key] != prior[key] for key in ('status', 'File', 'frames', 'loop')) or
                clip['packed_SHA256'] == prior['packed_SHA256']):
            raise ValueError(f'{slot} changed its binding or length, or has the historical motion')
    def posture(trace):
        idle = [row for row in trace['crouch'] if row['status'] == 0x1D]
        head_heights = [row['helmet_top'] for row in idle]
        return dict(helmet_drop=trace['stand']['helmet_top']-float(np.median([row['helmet_top'] for row in idle])),
                    sole_range=[min(min(row['right_sole'],row['left_sole']) for row in trace['crouch']),
                                max(min(row['right_sole'],row['left_sole']) for row in trace['crouch'])],
                    held_helmet_range=[min(head_heights),max(head_heights)], held_ticks=len(idle),
                    deepest_held_helmet_top=min(head_heights), units='native stage world units')
    posture_old, posture_new = posture(old), posture(new)
    if (posture_new['helmet_drop'] <= posture_old['helmet_drop'] or
            any(abs(v) > max(5.,max(map(abs, posture_old['sole_range']))+2.) for v in posture_new['sole_range'])):
        raise ValueError(f'Crouch helmet failed to settle deeper than R14: {posture_old} -> {posture_new}')
    contact = {}
    def strike_margins(slot, hits):
        if slot == 'UAIR':
            return [h['center_relative'][1]-h['helmet_top_relative'] for h in hits]
        if slot == 'DAIR':
            return [h['other_sole_relative']-h['center_relative'][1] for h in hits]
        return [h['center_relative'][0] * (-1 if slot == 'BAIR' else 1) for h in hits]

    for slot, by_facing in new['attacks'].items():
        contact[slot] = dict(margin_reference={
            'UAIR': 'hit center above helmet top', 'DAIR': 'hit center below the other sole',
            'BAIR': 'hit center behind fighter origin'}.get(slot, 'hit center ahead of fighter origin'))
        for facing, row in by_facing.items():
            prior = old['attacks'][slot][facing]
            hits = row['contacts']
            joint, *offset = AERIALS[slot]
            if (any(h['nearest_visible'] > h['radius']+.5 or h['joint'] != joint or h['offset'] != offset
                    or h['radius'] != 35 for h in hits) or
                    {r['damage'] for r in hits} != {r['damage'] for r in prior['contacts']} or
                    row['exit_route'] != prior['exit_route']):
                raise ValueError(f'{slot}/{facing} failed its native limb or damage check')
            lane = strike_margins(slot, hits)
            prior_lane = strike_margins(slot, prior['contacts'])
            if min(lane) <= 0:
                raise ValueError(f'{slot}/{facing} collision is outside its intended attack direction: {lane}')
            contact[slot][facing] = dict(joints=sorted({h['joint'] for h in hits}), exit=row['exit_route'],
                closest_visible_max=max(h['nearest_visible'] for h in hits), active_ticks=sorted({h['tick'] for h in hits}),
                directional_margin_range=[min(lane),max(lane)],
                R14_directional_margin_range=[min(prior_lane),max(prior_lane)])
        right, left = by_facing['1']['contacts'], by_facing['-1']['contacts']
        deviation = float(np.max(np.abs(np.array([r['center_relative'] for r in right]) -
                                        np.array([r['center_relative'] for r in left]))))
        if deviation > 1.0:
            raise ValueError(f'{slot} facing-mirrored contacts diverged by {deviation:.3f} model units')
        contact[slot]['facing_mirror_max_error'] = deviation
    return dict(R14_ROM_SHA256=before['rom_sha256'], R15_ROM_SHA256=after['rom_sha256'],
                crouch={'R14':posture_old,'R15':posture_new}, aerials=contact)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--capture', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--baseline-receipt', type=Path)
    p.add_argument('--uppercut', action='store_true', help='Verify the R17 upward strike in both directions')
    p.add_argument('--arena', action='store_true', help='Check live idle head and antenna transforms')
    a=p.parse_args()
    if a.uppercut and a.baseline_receipt:
        p.error('R17 uses the compiled R16 reach control, not the R14 crouch comparison')
    def scenario(cpu, rom, labels, files, own, actor, fp, run, report):
        report['schema']='bomberman-native-aerial-crouch-v1'
        collect(cpu, rom, labels, files, actor, fp, run, report, uppercut=a.uppercut, arena=a.arena)
        if a.baseline_receipt:
            report['comparison'] = compare(json.loads(a.baseline_receipt.read_bytes()), report)
    sys.argv=[battle.__file__, '--capture', str(a.capture), '--output', str(a.output)]
    battle.main(battle_scenario=scenario)


if __name__=='__main__':
    main()
