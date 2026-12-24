"""Run both throws, the victim and the next grab through the R44 release fixture."""
from body import *
lease()
folder=OUT/sys.argv[1]
file=next(folder.glob('*.z64'))
build=read(folder/'build.json')
assert build['sha256']==sha(file)
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests'),str(ROOT/'scripts/ssb64_model')]
# Load the local fixture before check_throw_release sets up the R44 workspace.
from tests import test_drmundo_grabs_runtime as native
import check_throw_release as harness
harness.WORK=ROOT
harness.OUT=folder
harness.ROM=file.name
labels=harness.symbols(folder/'logfile.log')
# Supply the labels expected by the existing carrier test without changing the ROM.
for name,address in list(labels.items()):
    if 'Dragonite' in name or 'DRAGONITE' in name:
        labels[name.replace('Dragonite','DrMundo').replace('DRAGONITE','DRMUNDO')]=address
native.GRABS={k:dict(v) for k,v in native.GRABS.items()}
native.GRABS['GRAB'].update(on=10,off=14,duration=26)
native.GRABS['GRAB_PULL'].update(duration=18)
native.GRABS['THROW_F'].update(damage=14,duration=44,release=20)
native.GRABS['THROW_B'].update(damage=16,duration=48,release=22)
class DragoniteCase(native.MundoGrabRuntimeTests):
    def fixture(self,**kwargs):
        cpu=super().fixture(**kwargs)
        # Stub only the new throw spark at the native graphics service.
        cpu.traps[0x800EABDC]=lambda c:c.r.__setitem__(2,0)
        return cpu
fixture=harness.load_case('Dragonite',native,DragoniteCase,
    dict(packages={'DRAGONITE':build['fighter_id']}),labels)
rows=[]
for facing in (1,-1):
    for back in (False,True):
        rows.append(harness.exercise('Dragonite',native,fixture,facing,back))
        print(rows[-1])
write(folder/'release.json',dict(sha256=build['sha256'],rows=rows))
