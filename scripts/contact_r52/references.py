"""Use the exact local R51 baseline, including its original native replays when available."""
import sys,os,shutil,json,subprocess,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
D=ROOT/'artifacts/contact-r52-cpu'
known=ROOT/'artifacts/contact-r52/r51/candidate'
base=ROOT/'artifacts/polish-r51/candidate'
dest=D/'r51/candidate'
assert __debug__ and os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
sha='c9ef32a79efce6a32b0357d88b1b73e6bbcb5d612993d06eccc4a363e4b8df26'
assert json.loads((base/'qualification.json').read_bytes())['rom']==sha
with (base/'ssb64asm_extra.z64').open('rb') as s:
    assert hashlib.file_digest(s,'sha256').hexdigest()==sha
dest.mkdir(exist_ok=True,parents=True)
for name in ['ssb64asm_extra.z64','build.json','symbols.log']:
    if not (dest/name).exists():shutil.copyfile(base/name,dest/name)
for prefix,keys,entry in [('scene',['jab1','jab2','up'],[HERE.parent/'contact_r49/scenes.py',str(dest.parent)]),
                          ('pair',['size','short','open','hold','lift'],[HERE/'duel.py','r51'])]:
    missing=[]
    for key in keys:
        path=known/f'{prefix}-{key}.json'
        if not path.is_file():
            missing.append(key)
        else:
            assert json.loads(path.read_bytes())['rom']==sha
            shutil.copyfile(path,dest/path.name)
    if missing:
        subprocess.run([sys.executable,'-B','-u',*entry,*missing],cwd=ROOT,check=True)
    print(prefix,len(keys),'R51 references',sha)
