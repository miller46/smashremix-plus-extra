"""Run the normal installed-package workflow in the private copy of the checkout."""
from clinic import *
import shutil,subprocess
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
name=sys.argv[1]
dest=OUT/name
dest.mkdir(exist_ok=True)
assert not (dest/'build.json').exists()
assert files(SRC)==read(LAST/'M07b/build.json')['inputs']
assert digest(WORK/'src/InputDelay.asm')==digest(ROOT/'src/InputDelay.asm')==digest(WORK/'smashremix/src/InputDelay.asm')
for rel in ['build.py','specials/build.py','specials/verify_saved.py','specials/check.py',
            'specials/check_fire.py','specials/check_pulse.py','specials/hand.py','movement/core.py','movement/acting.py','ground/casebook.py','ground/verify.py','aerials/ward.py','aerials/verify.py','combat_data.py','grab_data.py','ground/rounds.py','grapple/clinic.py','grapple/hold.py','grapple/carry.py','grapple/verify.py']:
    out=WORK/'scripts/drmundo'/rel
    out.parent.mkdir(exist_ok=True)
    shutil.copy2(ROOT/'scripts/drmundo'/rel,out)
shutil.copy2(ROOT/'scripts/audit_grab_wait.py',WORK/'scripts/audit_grab_wait.py')
area=WORK/'artifacts/drmundo/specials'
old=set(area.glob('rebuild-*'))
subprocess.run([sys.executable,'-B','-u','scripts/drmundo/build.py'],cwd=WORK,check=True,timeout=800)
run,=set(area.glob('rebuild-*'))-old
for file in run.iterdir():shutil.copy2(file,dest/file.name)
record=read(dest/'build.json')
assert files(PKG)==record['inputs']
assert digest(dest/'ssb64asm_extra.z64')==record['sha256']==read(dest/'checks.json')['sha256']
print(name,record['id'],record['sha256'],flush=True)
