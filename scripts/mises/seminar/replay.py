"""Rebuild a new scoped ROM from the exact checkpoint, without running procedural authorship."""
from stage import *
from review import read
from smashremix_extra.audio import vadpcm

def main(v):
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1' and re.fullmatch('L[0-9]+[a-z]?',v)
    out=HOME/v
    assert not out.exists(),out
    source=BASE.parent/'_MisesSeminar/Mises'
    start()
    out.mkdir()
    pkg=out/'Mises'
    shutil.copytree(source,pkg)
    assert inputs(source)==inputs(pkg)
    author(out,'verify')
    assert inputs(source)==inputs(pkg),[k for k,h in inputs(source).items() if inputs(pkg).get(k)!=h]
    for name,short in [('slam','book'),('announcer','call')]:
        vadpcm.write_wav(out/(short+'.wav'),*vadpcm.decode_aifc((pkg/'sounds'/(name+'.aifc')).read_bytes()))
    build(out)
    from check_rom import verify
    verify(out)
    from scripts.mises.seminar.native_fall import run_falls
    run_falls(out)

if __name__=='__main__':main(sys.argv[1])
