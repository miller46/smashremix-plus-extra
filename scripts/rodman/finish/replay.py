"""Re-export a specific saved candidate, including the head bank and moves, without authoring."""
from pathlib import Path
import json,os,sys
import pipeline

def verify(out):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    source=out/'Rodman'
    expected=pipeline.R.read(out/'sources.json')
    assert all(pipeline.sha(source/k)==digest for k,digest in expected.items())
    replay=out/'reopen'
    replay.mkdir()
    pipeline.shutil.copytree(source,replay/'Rodman')
    pipeline.write(replay/'package.json',expected)
    check=replay/'export'
    check.mkdir()
    pipeline.create(check,pipeline.R.read(source/'court.json')['phase'],True,replay/'Rodman')
    assert (out/'heads.json').read_bytes()==(check/'heads.json').read_bytes()
    for f in (out/'bodies').glob('*.bin'):
        assert f.read_bytes()==(check/'bodies'/f.name).read_bytes()
    pipeline.write(out/'reopen.json',dict(verified_inputs=len(expected),scene=expected['rodman.blend']))
    print('Reopened and compared',len(expected),'package inputs')
if __name__=='__main__':
    target=pipeline.base.HOME/sys.argv[1]
    verify(target)
    if 'game' in sys.argv:
        if pipeline.R.read(target/'Rodman/court.json')['phase']==6:
            from scripts.rodman.polish import scrimmage
        else:import scrimmage
        scrimmage.run(target)
