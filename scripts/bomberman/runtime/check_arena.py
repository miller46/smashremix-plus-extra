"""Inspect the two actual draw calls during the native controller trace."""
import numpy as np

from scripts.bomberman.bm64_appearance import BALL


def draw_yaw(cpu, run, labels, owner, head, sprite):
    """Capture the render entry pose, then let the wrapper restore the joint.

    Stop at the native renderer. The actor simulation has no camera, display
    list buffer or graphics processor. The entire fighter-side wrapper runs.
    """
    renderer = 0x80013E68 if sprite else 0x800F293C
    name = 'display_' if sprite else 'fighter_draw_'
    entry = cpu.read(owner + 0x2C)
    if entry != labels['Bomberman.BombermanSprites.' + name] or renderer in cpu.traps:
        raise ValueError(f'Unexpected display binding for {name} at {entry:#x}')
    before = cpu.read(head + 0x34)
    calls = []

    def boundary(q):
        calls.append((q.r[4], q.read(head + 0x34)))

    cpu.traps[renderer] = boundary
    try:
        run(entry, owner)
    finally:
        del cpu.traps[renderer]
    if len(calls) != 1 or calls[0][0] != owner or cpu.read(head + 0x34) != before:
        raise ValueError(f'Unbalanced render or changed gameplay pose for {name}')
    return calls[0][1]


def check_idle(cpu, actor, fp, facing, tick, point, report, run, labels):
    rows = report.setdefault('arena_idle', {})[str(facing)] = []
    for _ in range(19):
        tick()
        if cpu.read(fp + 0x24) != 0xA:
            raise ValueError('Expected Idle')
        head, neck = cpu.read(fp + 0x918), cpu.read(fp + 0x914)
        gobj = cpu.read(0x80046724)
        for _ in range(256):
            if not gobj or (cpu.read(gobj) == 0x424D5352 and cpu.read(gobj + 0x84) == actor):
                break
            gobj = cpu.read(gobj + 4)
        if not gobj or cpu.read(gobj) != 0x424D5352 or cpu.read(gobj + 0x84) != actor:
            raise ValueError('Missing owned antenna sprite')
        node = cpu.read(gobj + 0x74)
        if cpu.read(node + 0x84) != head or cpu.read(head + 0x14) != neck:
            raise ValueError('Incorrect native attachment')
        original = cpu.read(head + 0x34)
        yaw = draw_yaw(cpu, run, labels, actor, head, False)
        if draw_yaw(cpu, run, labels, gobj, head, True) != yaw:
            raise ValueError('Helmet and antenna render with different rotations')
        if yaw != (original & 0x7FFFFFFF) | (0x80000000 if facing > 0 else 0):
            raise ValueError('Rendered yaw differs from the facing-adjusted authored angle')
        flex = [cpu.float_at(neck + i) for i in (0x1C, 0x24)]
        anchor = [cpu.float_at(node + i) for i in (0x1C, 0x20, 0x24)]
        np.testing.assert_allclose(anchor, np.array(BALL) + [0, *flex], atol=.001)
        # Measure the world direction of the captured pose with the game's
        # joint transform helper, outside of the display callback stack.
        try:
            cpu.write(head + 0x34, yaw)
            gaze = point(head, (0, 0, 10)) - point(head, (0, 0, 0))
            rows.append(dict(tick=cpu.float_at(actor + 0x78), yaw=cpu.float_at(head + 0x34),
                             forward=gaze.tolist(), local_flex=flex, anchor=anchor))
        finally:
            cpu.write(head + 0x34, original)
    print('Idle', facing, rows[-1], flush=True)
    if any(r['yaw'] * facing >= 0 or r['forward'][2] < 1 or r['forward'][0] * facing <= 0
           for r in rows[-4:]):
        raise ValueError('Helmet not turning toward the camera in both directions')
    if max(abs(r['local_flex'][0]) for r in rows) < .2:
        raise ValueError('No spring in the held pose')
