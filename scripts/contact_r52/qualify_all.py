"""Serialize R52 checks under a single shared lease, with a log per step."""
from pathlib import Path
import os,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[2]
HERE=ROOT/'scripts/contact_r52'
D=ROOT/'artifacts/contact-r52-cpu'
assert __debug__ and os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
tasks={
    'stage':'roster.py stage',
    'build':'roster.py build',
    'cpu':'cpu.py',
    'references':'references.py',
    'air':'air.py',
    'review':'roster.py review',
    'pose':'compare.py',
    'smoke':'roster.py suite boot payloads dragon motion portraits dispatch humans',
    'before':'audit.py r51',
    'after':'audit.py r52',
    'prior':'roster.py six',
    'pairs':'duel.py r52',
    'follow':'follow.py',
    'regress':'roster.py suite',
    'verify':'report.py',
    'publish':'roster.py publish',
}
failed=[]
for key in sys.argv[1:]:
    if key=='publish' and failed:break
    print(time.ctime(),key,flush=True)
    entry,*args=tasks[key].split()
    with (D/(key+'.log')).open('ab') as log:
        job=subprocess.run([sys.executable,'-B','-u',str(HERE/entry),*args],cwd=ROOT,
                           stdout=log,stderr=subprocess.STDOUT,timeout=5400)
    if job.returncode:
        print('FAILED',key,flush=True)
        failed.append(key)
        if key in ('stage','build','references'):break
print(time.ctime(),'finished',flush=True)
if failed:raise SystemExit(str(failed))
