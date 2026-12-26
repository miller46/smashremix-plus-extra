"""One lease, one process at a time. Keep logs separate for retries."""
from build import HERE,ROOT,D,C,b,read
import sys
import time
import subprocess

b.lease()
checks = {
    'quick':'build.py suite boot payloads polish kamek gyarados mises blitz motion dragon',
    'art':'visual.py',
    'combat':'combat.py',
    'cpu':'combat.py cpu',
    'match':'match.py taps',
    'charge':'match.py charge',
    'all':'build.py suite',
    'roster':'recovery.py',
    'publish':'publish.py',
}
fail=[]
for key in sys.argv[1:]:
    if key=='publish' and fail:
        break
    cmd=checks[key].split()
    print(time.ctime(),key,flush=True)
    with (D/(key+'.log')).open('ab') as log:
        result=subprocess.run([sys.executable,'-B','-u',HERE/cmd[0],*cmd[1:]],cwd=ROOT,
                              stdout=log,stderr=subprocess.STDOUT,timeout=5200)
    if result.returncode:
        print('FAILED',key,flush=True)
        fail.append(key)
print(time.ctime(), 'done',fail,flush=True)
if fail:raise SystemExit(1)
