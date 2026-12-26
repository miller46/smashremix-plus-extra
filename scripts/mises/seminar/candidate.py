"""Finish, review and check one artifact folder under a single heavy lease."""
from stage import *
import finish
from viewer import inspect,study,reel,seams
from check_rom import verify

def review(out):
    pair=inspect(out)
    study(out,pair)
    reel(out,pair)
    seams(out)
    return pair

if __name__=='__main__':
    v=sys.argv[1]
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1' and re.fullmatch('L[0-9]+[a-z]?',v)
    out=HOME/v
    if not (out/'build.json').exists():finish.finish(out)
    pair=review(out)
    verify(out)
    from scripts.mises.seminar.polish import proof
    proof(out,pair)
    from scripts.mises.seminar.native_fall import run_falls
    run_falls(out)
