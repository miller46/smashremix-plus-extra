"""Relate active hit centers to packed hands, feet, axe and cab in local space."""
from pathlib import Path
import base64
import json
import re
import sys

import numpy as np


ROOT = Path(__file__).resolve().parents[2]


def array(data):
    return np.frombuffer(base64.b64decode(data), '<f4')


def measure(out):
    html = (out/'index.html').read_text(encoding='utf8')
    data = json.JSONDecoder().raw_decode(html.split('const p=', 1)[1])[0]
    actors = data['actors']
    fighter = out/'fighters/Optimus'
    slots = json.loads((fighter/'animation_sources.json').read_bytes())
    rows = {}
    for name in ['attacks_data', 'combat_data', 'dash_data', 'Prime']:
        src = (fighter/(name+'.asm')).read_text()
        if name == 'Prime':
            src = src.split('scope PrimeMoves {')[1]
        for line in src.splitlines():
            if re.fullmatch(r'    \w+:', line):
                slot = line.strip()[:-1].upper()
                t = 0
            elif 'Moveset.WAIT(' in line:
                t += int(line.split('(')[1].split(')')[0])
            elif 'Moveset.HITBOX(' in line:
                fields = list(map(int, line.split('(')[1].split(')')[0].split(',')))
                j = fields[0]-4
                radius = fields[6]
                actor = actors[{'AXE':3, 'RAM':1}.get(slot,0)]
                assert slot in slots
                m = array(actor['clips'][slot]['world']).reshape(-1,25,3,4)[t,j]
                verts = array(actor['mesh']['verts']).reshape(-1,4)
                pos = verts[verts[:,0] == j,1:]
                center = np.array(fields[3:6])
                nearest = np.linalg.norm(pos-center, axis=1).min()
                world = m @ np.r_[center,1]
                assert nearest < radius, (slot, j, nearest)
                rows.setdefault(slot, []).append(dict(tick=t, joint=j, radius=radius,
                    damage=fields[9], xyz=world.round(1).tolist(), nearest=round(float(nearest),2)))
    expected = set(('JAB_1 JAB_2 FTILT_HIGH FTILT FTILT_LOW UTILT DTILT DASH_ATTACK '
                    'FSMASH USMASH DSMASH NAIR FAIR BAIR UAIR DAIR AXE BOOST RAM').split())
    assert set(rows) == expected, expected.symmetric_difference(rows)
    for slot, events in rows.items():
        print(slot, [(e['tick'], int(e['xyz'][1]), int(e['xyz'][2])) for e in events])
    report = dict(note='First scheduled tick per hitbox in unscaled rig coordinates. Fold enters ram after 8 ticks. No victim model, travel or collision prediction.', boxes=rows)
    (out/'candidate/reach.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    measure(ROOT/'artifacts/optimus'/sys.argv[1])
