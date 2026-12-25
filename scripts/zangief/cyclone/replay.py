"""Compile a fresh private test of the matched Red Cyclone package, leaving the roster intact."""
import json,os,sys,shutil,re,subprocess
from pathlib import Path
from stage import build,D,ROOT,sha,OLD
HERE=Path(__file__).resolve().parent
CHECKPOINT=ROOT/'extra_characters/_ZangiefCyclone'
def snapshot(v):
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    original=json.loads((CHECKPOINT/'package.json').read_bytes())['build']
    assert re.fullmatch(original[:3]+r'[a-z0-9]+',v)
    out=D/v
    out.mkdir(exist_ok=False,parents=True)
    pkg=out/'Zangief'
    shutil.copytree(CHECKPOINT/'Zangief',pkg)
    manifest=json.loads((CHECKPOINT/'package.json').read_bytes())
    for rel,digest in manifest['files'].items():
        data=(pkg/rel).read_bytes()
        if rel.endswith(('.asm','.txt','.md','.yaml','.json')):data=data.replace(b'\r\n',b'\n')
        import hashlib
        assert hashlib.sha256(data).hexdigest()==digest,rel
    build(v,frozen=True)
    for test in ['callbacks','contact','audit']:
        subprocess.run([sys.executable,str(HERE/(test+'.py')),v]+(['--full'] if test=='audit' else []),
                       cwd=ROOT,check=True,stdout=sys.stdout,stderr=sys.stderr,
                       creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW)
if __name__=='__main__':snapshot(sys.argv[1])
