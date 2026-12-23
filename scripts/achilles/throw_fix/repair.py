"""Install the GrabWait input handler in the native interrupt slot, not the exit slot."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'ground'))
from stage import PARENT,PREVIOUS,DEST,OUT
from scripts.build_bomberman_motion29 import inventory,digest

def read(p):
    return json.loads(p.read_bytes())

def save(p,data):
    p.write_bytes((json.dumps(data,indent=2,allow_nan=False)+'\n').encode())

def install():
    original=read(PREVIOUS/'A09/build.json')
    assert inventory(PARENT)==original['inputs']==inventory(DEST)
    key='AchillesGrabs.asm'
    src=(PARENT/key).read_bytes()
    old=b'li t0,wait_interrupt_\n        sw t0,0x9D8(a0)'
    new=b'li t0,wait_interrupt_\n        sw t0,0x9DC(a0) // interrupt. 0x9D8 runs inside SetStatus before status changes.'
    assert src.count(old)==1
    (DEST/key).write_bytes(src.replace(old,new))
    manifest='source-manifest.json'
    base=read(PARENT/manifest)
    base.update(schema='achilles-throw-fix-a10',prior=digest(PARENT/manifest))
    base['files'][key]=digest(DEST/key)
    (DEST/'README.md').write_bytes(b"""# Achilles A10
Keep this package together. The A09 body, animations, and announcer are unchanged.
See docs/achilles-throw-crash.md for the GrabWait callback repair and evidence.
""")
    base['files']['README.md']=digest(DEST/'README.md')
    save(DEST/manifest,base)
    files=inventory(DEST)
    assert set(files)==set(original['inputs'])
    assert {k for k in files if files[k]!=original['inputs'][k]}=={key,manifest,'README.md'}
    assert base['files']=={k:v for k,v in files.items() if k!=manifest}
    print('Matched inputs',len(files),'only runtime change is the GrabWait interrupt offset')

if __name__=='__main__':install()
