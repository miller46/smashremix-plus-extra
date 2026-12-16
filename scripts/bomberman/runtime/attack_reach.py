"""Measure attack intervals and reach from the two compiled Bomberman fighters."""
import struct

import numpy as np

from scripts.bomberman.runtime.audit_pose_contacts import FT, worlds
from scripts.bomberman.runtime.smash_reach import geometry
from gamedata import read_hurtboxes


STATUS = {'JAB1': 0xBE, 'JAB2': 0xBF, 'JAB3': 0xDC, 'UTILT': 0xC7, 'DTILT': 0xC9,
          'FSMASH': 0xCC, 'USMASH': 0xCF, 'DSMASH': 0xD0, 'NAIR': 0xD1, 'UAIR': 0xD4, 'DAIR': 0xD5}


def command_bytes(rom, labels, slot):
    """Read a complete linear attack script, advancing over the five-word Make Attack packets."""
    start = labels['Bomberman.BombermanMoves.' + slot]
    cursor = start
    while cursor - start < 256:
        word = rom.word(cursor)
        cursor += 20 if word >> 26 == 3 else 4
        if not word:
            return bytes(rom.block(start, cursor - start))
    raise ValueError(f'{slot} has no End command')


def decode_hits(script, revision=None):
    """Only contact dimensions and its following wait may differ from the R15 command stream."""
    expected = bytearray(script)
    hits = []
    cursor = tick = 0
    while cursor < len(script):
        word = struct.unpack_from('>I', script, cursor)[0]
        if word >> 26 == 1:
            tick += word & 0xFFFF
        if word >> 26 != 3:
            cursor += 4
            continue
        size, x, y, z, wait, end = struct.unpack_from('>Hhhh8xII', script, cursor+4)
        if wait >> 16 != 0x0400 or end != 0x18000000 or not wait & 0xFFFF:
            raise ValueError('Expected one continuous active window before Clear Hitboxes')
        if revision:
            offset, radius, duration = revision
            struct.pack_into('>Hhhh', expected, cursor+4, 2*radius, *offset)
            struct.pack_into('>I', expected, cursor+20, 0x04000000 | duration)
        hits.append(dict(first=tick, last=tick+(wait & 0xFFFF)-1, joint=(word >> 13) & 0xFF,
                         offset=[x, y, z], radius=size/2, damage=(word >> 5) & 0xFF))
        cursor += 20
    return hits, bytes(expected)


def idle_target(model, idle):
    """Get the opposing idle fighter's hurtboxes in world units relative to its stage origin."""
    scale = struct.unpack_from('>f', model.main, model.attr)[0]
    push = struct.unpack_from('>f', model.main, model.attr+0x80)[0]
    pose = worlds(model, FT.load(model, idle, flags=1))[0]
    boxes = read_hurtboxes(model.main, model.attr)
    return dict(push=push, scale=scale, centers=np.array([b['offset'] for b in boxes]),
                halves=np.array([b['size'] for b in boxes]) / 2,
                matrices=np.array([pose[b['joint'], :3] * scale for b in boxes]))


def standing_contact(target, centers, radius, behind):
    """Sample a standing mirror at touching push widths, then in 5-unit steps out of range."""
    # Front-to-front puts the opposing fighter at twice the compiled push halfwidth.
    # Project a witness into each local box, then measure that point in world units.
    gaps = np.arange(0., 505., 5.)
    local = centers if behind else centers * [-1, 1, -1]
    local = local[:, None, :] + np.column_stack((np.zeros((len(gaps), 2)), 2 * target['push'] + gaps))
    axes = target['matrices'][:, :, :3]
    delta = local[:, :, None] - target['matrices'][:, :, 3]
    points = np.einsum('bij,tgbj->tgbi', np.linalg.inv(axes), delta)
    bounds = target['halves']
    witness = np.clip(points-target['centers'], -bounds, bounds) + target['centers']
    distances = np.linalg.norm(np.einsum('bij,tgbj->tgbi', axes, witness)-delta, axis=3)
    hit = np.min(distances, axis=2) <= radius
    at_least_once = gaps[np.any(hit, axis=0)]
    return dict(adjacent_idle_ticks=int(np.count_nonzero(hit[:, 0])),
                extra_gap=float(at_least_once[-1]) if at_least_once.size else None)


def measure(model, clouds, target, slot, packed, hits):
    flags = 0x40000001 if slot == 'FSMASH' else 1
    motion = FT.load(model, packed, flags=flags)
    if motion['note'] or motion['loop'] or len(hits) != (2 if slot == 'DSMASH' else 1):
        raise ValueError(f'{slot} has invalid motion or hit count')
    poses = worlds(model, motion)
    scale = target['scale']
    travel = np.zeros(len(poses))
    if slot == 'FSMASH':
        travel = np.array(motion['values']['TransN']['tz']) * scale
        if len(travel) != len(poses) or travel[0] or np.any(np.diff(travel) < 0):
            raise ValueError('Forward smash must carry a forward step through recovery')
    for index, hit in enumerate(hits):
        joint, radius = hit['joint'], hit['radius']
        if hit['last'] >= len(poses) - 1:
            raise ValueError(f'{slot} finishes before its last hit clears')
        active = slice(hit['first'], hit['last']+1)
        matrices = poses[active, joint-4, :3] * scale
        center = matrices @ [*hit['offset'], 1]
        body = clouds[joint] @ matrices[:, :, :3].transpose(0, 2, 1) + matrices[:, None, :, 3]
        nearest = np.linalg.norm(body-center[:, None], axis=2).min(axis=1)
        if np.max(nearest) > radius + .5:
            raise ValueError(f'{slot} missed its visible striking limb by {np.max(nearest)-radius:.1f}')
        center[:, 2] += travel[active]
        hit.update(max_distance_to_visible_limb=float(np.max(nearest)),
                   forward=float(np.max(center[:, 2])+radius), backward=float(radius-np.min(center[:, 2])),
                   top=float(np.max(center[:, 1])+radius), bottom=float(np.min(center[:, 1])-radius),
                   center_forward_up_depth=center[:, [2, 1, 0]].round(3).tolist())
        if slot not in ('FSMASH', 'NAIR', 'UAIR', 'DAIR'):
            hit.update(standing_contact(target, center, radius, behind=index == 1))
    return dict(motion_ticks=len(poses)-1, travel=float(travel[-1]), hits=hits)


def summary(slot, attack):
    hits = attack['hits']
    result = dict(active=[[hit['first'], hit['last']] for hit in hits],
                  forward=hits[0]['forward'], top=hits[0]['top'], bottom=hits[0]['bottom'])
    if slot == 'DSMASH':
        result['backward'] = hits[1]['backward']
        result['rear_extra_gap'] = hits[1]['extra_gap']
    if slot == 'FSMASH':
        result['travel'] = attack['travel']
    if 'adjacent_idle_ticks' in hits[0]:
        result['adjacent_idle_ticks'] = hits[0]['adjacent_idle_ticks']
        result['extra_gap'] = hits[0]['extra_gap']
    return result


def compare(previous, current, aliases, routes, plan, versions=('R15', 'R16')):
    old_rom, old_labels, old_files = previous
    rom, labels, files = current
    fighter = labels['Character.BOMBERMAN_character_struct']
    model, clouds = geometry(*(files[rom.word(fighter+i)] for i in (0, 12, 0x18)), glove_joints=(6, 12))
    target = idle_target(model, bytes(files[aliases['IDLE']].extract('data')))
    report = dict(summary={}, details={}, fighter_scale=target['scale'], idle_separation=2*target['push'],
                  method='Compiled commands and native motion samples in stage units. +Z is forward. '
                         'An adjacent target uses a facing Bomberman’s frame-zero idle boxes. '
                         'Extra gap is the largest sampled separation beyond the push widths with overlap, in steps of 5. '
                         'This geometric comparison excludes movement, hitstun and opponent response.')
    for slot, change in plan.items():
        if ['action', STATUS[slot]] not in routes[slot]:
            raise ValueError(f'{slot} missing its effective native status')
        control = command_bytes(old_rom, old_labels, slot)
        candidate = command_bytes(rom, labels, slot)
        before, expected = decode_hits(control, change)
        if candidate != expected:
            raise ValueError(f'{slot} changed combat data, startup, or another event outside its revision')
        after, _ = decode_hits(candidate)
        pair = {}
        report['details'][slot] = pair
        for tag, table, hits in [(versions[0], old_files, before), (versions[1], files, after)]:
            packed = bytes(table[aliases[slot]].extract('data'))
            pair[tag] = measure(model, clouds, target, slot, packed, hits)
        old, new = (summary(slot, pair[tag]) for tag in versions)
        report['summary'][slot] = dict(zip(versions, (old, new)))
        if slot == 'FSMASH' and abs(new['travel'] - 260*target['scale']) > .01:
            raise ValueError('Forward smash must finish its 260-unit root translation')
        metrics = {'FSMASH': ('forward', 'travel'), 'DSMASH': ('forward', 'backward'),
                   'USMASH': ('top', 'forward'), 'UTILT': ('top',), 'UAIR': ('top', 'forward'),
                   'DAIR': ('bottom',)}.get(slot, ('forward',))
        for metric in metrics:
            gain = old[metric] - new[metric] if metric == 'bottom' else new[metric] - old[metric]
            if gain <= 0:
                raise ValueError(f'{slot} lost {metric} reach from {versions[0]}: {old} -> {new}')
    return report
