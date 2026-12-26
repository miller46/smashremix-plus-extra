"""Reuse the pinned Bomberman tests, specifying the R51 launch velocity."""
import sys,inspect
from pathlib import Path

def configure(path):
    filename=str(path)
    mod=dict(__name__='r51_bomb',__file__=filename)
    exec(compile(path.read_bytes(),filename,'exec'),mod)
    base=mod['B']
    from textwrap import dedent
    for k in ('test_release_once_on_repeated_skipped_and_landing_frames',
              'test_kick_only_own_grounded_matching_descriptor_preserves_fuse',
              'test_kicked_bomb_fighter_contact_detonates_but_floor_landing_stays_timed'):
        src=dedent(inspect.getsource(getattr(base.BombermanRuntimeTests,k)))
        assert src.count('0x2C),44.')==1
        exec(compile(src.replace('0x2C),44.','0x2C),52.'),filename,'exec'),vars(base))
        setattr(mod['Feedback'],k,getattr(base,k))
    return mod

if __name__=='__main__':
    path=Path(sys.argv.pop(1))
    configure(path)['main']()
