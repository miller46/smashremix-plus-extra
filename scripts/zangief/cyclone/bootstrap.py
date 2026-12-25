"""Prepare the original inputs for a local authoring pass. Never replace an earlier capture."""
from pathlib import Path
import sys,os,json,shutil
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from scripts.blitz_humanoid.profile import read_donor
from stage import sha,D,OLD
from review import S
def prepare():
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    D.mkdir(exist_ok=True,parents=True)
    if not OLD.exists():
        shutil.copytree(ROOT/'extra_characters/Zangief',OLD)
    assert (OLD/'ground-kit-source.json').is_file()
    lock=json.loads((ROOT/'scripts/zangief/source-lock.json').read_bytes())
    for name,item in lock['files'].items():
        if name.endswith(('.obj','.bmp','.mtl')):assert sha(S/name)==item['sha256'],name
    donor=D/'donor';donor.mkdir(exist_ok=True)
    profile=json.loads((OLD/'profile.json').read_bytes())
    if not all((donor/(k+'.bin')).is_file() for k in ('main','character')):
        _,main,character=read_donor(ROOT/'smashremix/roms/original.z64')
        for k,b in [('main',main),('character',character)]:
            import hashlib
            assert hashlib.sha256(b).hexdigest()==profile['donor'][k]['sha256']
            target=donor/(k+'.bin')
            if not target.exists():target.write_bytes(b)
    for k in ('main','character'):assert sha(donor/(k+'.bin'))==profile['donor'][k]['sha256']
    print('Matched original scene, source map set and both donor resources.')
if __name__=='__main__':prepare()
