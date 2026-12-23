"""Stage the previous checkpoint in a separate R43 workspace."""
from pathlib import Path
import os,sys,json,shutil,runpy
HERE=Path(__file__).resolve().parent
MOTION=HERE.parent/'motion'
sys.path.insert(0,str(MOTION))
import arms
from arms import ROOT,SOURCE
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
A03=arms.OUT.parent/'specials'
air='--air' in sys.argv or 'air' in sys.argv or Path(sys.argv[0]).resolve().parent==HERE.parent/'air'
throws='--throws' in sys.argv or 'throws' in sys.argv or Path(sys.argv[0]).resolve().parent==HERE.parent/'throws'
fury='--fury' in sys.argv or 'fury' in sys.argv or Path(sys.argv[0]).resolve().parent==HERE.parent/'fury'
polish='--polish' in sys.argv or 'polish' in sys.argv or Path(sys.argv[0]).resolve().parent==HERE.parent/'polish'
voice='--voice' in sys.argv or Path(sys.argv[0]).resolve().parent==HERE.parent/'voice'
repair='--throw-fix' in sys.argv or Path(sys.argv[0]).resolve().parent==HERE.parent/'throw_fix'
PREVIOUS=A03.parent/'voice' if repair else A03.parent/'polish' if voice else A03.parent/'fury' if polish else A03.parent/'throws' if fury else A03.parent/'air' if throws else A03.parent/'ground' if air else A03
PARENT=PREVIOUS/'workspace/extra_characters/Achilles'
OUT=A03.parent/('throw-fix' if repair else 'voice' if voice else 'polish' if polish else 'fury' if fury else 'throws' if throws else 'air' if air else 'ground')
WORK=OUT/'workspace'
DEST=WORK/'extra_characters/Achilles'
arms.OUT,arms.WORK,arms.DEST=OUT,WORK,DEST

def stage():
    from scripts.build_bomberman_motion29 import inventory
    previous='A09' if repair else 'A08' if voice else 'A07' if polish else 'A06b' if fury else 'A05' if throws else 'A04' if air else 'A03'
    assert inventory(PARENT)==json.loads((PREVIOUS/previous/'build.json').read_bytes())['inputs']
    runpy.run_path(str(MOTION/'build.py'),run_name='__main__')
    shutil.copytree(PARENT,DEST,dirs_exist_ok=True)
    assert inventory(PARENT)==inventory(DEST)

def dash_root():
    """Only the native, non-visual C0 travel program. The entire visible actor is ours."""
    import hashlib
    from scripts.scorpion.dash_layout import ROOT_SHA
    package=PARENT if repair or voice or polish or fury or throws or air else SOURCE.parent/'Scorpion'
    packet=(package/'animations/DASH_ATTACK.bin').read_bytes()
    carrier=packet[104:4*int.from_bytes(packet[6:8],'big')]
    assert hashlib.sha256(carrier).hexdigest()==ROOT_SHA
    return carrier

def distance():
    sys.path.insert(0,str(ROOT/'scripts/ssb64_model'))
    import figatree as ft
    return [r.get(6,0) for r in ft.simulate16(dash_root(),0,41)[0]]

if __name__=='__main__':
    if sys.argv[1]=='stage':
        stage()
        print('Prior package verified',PREVIOUS)
    else:runpy.run_path(str(MOTION/'build.py'),run_name='__main__')
