"""One-time source import from two local Git checkpoints. Normal exports use motions.blend."""
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'extra_characters/_BaseHuman'
TEMP = ROOT/'artifacts/base-human/seed'
RIG = 'humanoid-foundation-checkpoint-2026-09-19:extra_characters/Humanoid/'
ACTIONS = '1b9efe934093d9de90225cffc8b4b9c3327feb20:extra_characters/Scorpion/'
MIXED = ('RUN_TURN', 'DASH_ATTACK', 'JUMP_B', 'AIR_JUMP_B', 'ENTRY_START', 'ENTRY_END')


def read(ref, name):
    return subprocess.check_output(['git', 'show', ref+name], cwd=ROOT)


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def collect():
    if (BASE/'motions.blend').exists():
        raise FileExistsError('Preserve your editable motion library. Seed only in a new directory.')
    profile = read(RIG, 'profile.json')
    assert json.loads(profile) == json.loads(read(ACTIONS, 'profile.json'))
    save(BASE/'profile.json', profile)
    save(TEMP/'rig.blend', read(RIG, 'humanoid.blend'))
    save(TEMP/'actions.blend', read(ACTIONS, 'scorpion.blend'))
    bindings = json.loads(read(ACTIONS, 'animation_sources.json'))['bindings']
    keep = {k: v for k, v in bindings.items() if not k.startswith(('NSP_', 'USP_', 'DSP_'))
            and k not in ('FALL_SPECIAL', 'LANDING_SPECIAL')}
    save(TEMP/'sources.json', json.dumps(keep).encode())
    for name in MIXED:
        data = read(ACTIONS, 'animations/'+name+'.bin')
        # The engine consumes one hidden movement track before the visible body.
        start, end = (int.from_bytes(data[k:k+2], 'big')*4 for k in (2,6))
        assert start == 104 and start < end
        save(BASE/'roots'/(name+'.bin'), data[start:end])
    rules = BASE/'rules'
    for file in ['main_reqlist.txt','character_reqlist.txt','falcon_runtime.asm',
                 'additions/falcon_runtime.yaml','config.yaml']:
        save(rules/file, read(RIG,file))
    for file in ['Scorpion'+s+'.asm' for s in ('Motions','AirMotions','Attacks','Combat','Grabs',
                 'Dash','Entrance','Taunt')] + [s+'_data.asm' for s in ('attacks','combat','grabs','dash','menus')]:
        data = read(ACTIONS,file).decode().replace('Scorpion','Humanoid').replace('SCORPION','HUMANOID')
        data = data.replace('ninja arrival','arrival').replace('Existing nonloop voice only;', 'Quiet gesture;')
        data = ''.join(line for line in data.splitlines(True) if 'Moveset.VOICE' not in line)
        if file=='ScorpionGrabs.asm':
            assert 'sw t0,0x9DC(a0)' in data and 'sw t0,0x9D8(a0)' not in data
        save(rules/file.replace('Scorpion','Humanoid'), data.encode())


if __name__ == '__main__':
    collect()
