"""One bounded, private, matched author/build/review pass under scripts/heavy_resource.py."""
import os,sys,subprocess,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
D=ROOT/'artifacts/zangief/cyclone'
def run(*args):
    kw={'creationflags':subprocess.BELOW_NORMAL_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW} if os.name=='nt' else {}
    subprocess.run(list(map(str,args)),check=True,cwd=ROOT,stdout=sys.stdout,stderr=sys.stderr,timeout=570,**kw)
if __name__=='__main__':
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    blender,prior,v=sys.argv[1:4]
    assert all(re.fullmatch('Z[0-9]{2}[a-z0-9]*',k) for k in (prior,v))
    folder=D/v
    if prior=='Z01' and v!='Z01':
        run(sys.executable,ROOT/'tests/test_zangief_signatures.py','--rom',D/prior/'ZANGIEF-Z01-SRAM32.z64','--symbols',D/prior/'logfile.log','ZangiefCompiledTests')
    if not (folder/'shared').is_dir():
        run(blender,'-b','--threads','2','--factory-startup','--disable-autoexec','--python-exit-code','1','--python',HERE/'author.py','--',prior,v)
    step=int(v[1:3])
    if step==9 and not (folder/'build.json').exists() and (D/'Z08b/build.json').exists():
        run(sys.executable,HERE/'pair.py',v,'Z08b')
    if step>=7 and not (folder/'build.json').exists():
        run(sys.executable,HERE/'card.py',v)
    if not (folder/'build.json').is_file():run(sys.executable,HERE/'stage.py',v)
    groups=range(max(0,int(prior[1:3])+1),min(step+1,8)) if step!=1 else [0,1]
    if step>=8:groups=range(8)
    run(sys.executable,HERE/'review.py',v,*map(str,groups))
    if step>=5:run(sys.executable,HERE/'contact.py',v)
    if step>=3:run(sys.executable,HERE/'callbacks.py',v)
    if step>=10:
        run(sys.executable,HERE/'callbacks.py','Z09a','Specials.test_ground_travel')
        run(sys.executable,HERE/'feedback.py',v)
        run('node',HERE/'ringside_test.cjs',folder/'Playtest.html')
    if step>=7:run(sys.executable,HERE/'studio.py',v)
    if step>=9:
        run(sys.executable,HERE/'motion.py',v)
        run(sys.executable,HERE/'floor.py',v,'THROW_F','THROW_B','SPD_HOLD','SPD_RECOVERY','DTILT','DSMASH','LANDING_FAIR','LANDING_NAIR','SPD_START')
        run(sys.executable,HERE/'pair.py',v)
        if (D/'Z08b/build.json').exists():
            run(sys.executable,HERE/'pair.py','Z08b')
            run(sys.executable,HERE/'ringside.py',v,'Z08b')
            run('node',HERE/'ringside_test.cjs',folder/'Ringside.html')
    run(sys.executable,HERE/'audit.py',v,'--quick' if step<8 else '--full')
    if step>=8:run(sys.executable,HERE/'inherited.py',v)
    if step<3:
        run(sys.executable,ROOT/'tests/test_zangief_signatures.py','--rom',folder/('ZANGIEF-'+v+'-SRAM32.z64'),'--symbols',folder/'logfile.log','ZangiefCompiledTests')
