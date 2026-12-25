"""Re-use the reviewed native carrier and guard converters, preserving control tracks."""
from body import *
import subprocess, shutil, tempfile
lease()
base=ROOT/'artifacts/drmundo'
inv=base/'classic-11.11/inherited-bank-v1'
work=Path(tempfile.mkdtemp(prefix='gyarados-',dir=base))
def run(script,args):
    dest=work/script
    subprocess.run([sys.executable,'-B',Path(__file__).with_name('reaction_fit.py'),script,'--old-profile',ABI/'native-original-profile.json',
        '--profile',PKG/'profile.json','--output-dir',dest,*args],check=True)
    return dest
guard=run('shield_pose',['--donor',OUT])
shutil.copyfile(guard/'shield_pose.bin',PKG/'shield_pose.bin')
shutil.copyfile(guard/'shield-retarget.json',OUT/'guard.json')
bank=run('inherited_bank',['--inventory-dir',inv])
for f in (bank/'animations').glob('*.bin'):shutil.copyfile(f,PKG/'animations'/f.name)
shutil.copyfile(bank/'retarget-report.json',OUT/'bank.json')
(PKG/'inherited_bank.asm').write_text((bank/'inherited_bank.asm').read_text().replace('DrMundo','Gyarados').replace('DRMUNDO','GYARADOS'))
