"""Stage R52 from Git and apply the fighter-specific R53 export before assembly."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]),str(HERE.parent/'contact_r52')]
from scripts.contact_r52 import roster
from scripts.contact_r52.roster import parent, m, b, ROOT, A, ROM, digest, read, write

BASE = roster.D
D = parent.D = b.DEST = m.DEST = A/'recovery-r53'
W = parent.W = b.W = m.W = D/'workspace'
C = parent.C = b.OUT = m.OUT = D/'candidate'
E = parent.E = W/'extra_characters'
NAME = parent.NAME = b.RELEASE = m.RELEASE = 'EXTRA35-20261226R53-RECOVERY-SRAM96.z64'


def overlay(old):
    from tune import changes
    base = {(n,k): data for n,k,data in roster.overlay(old)}
    def previous(n,k):
        return base[n,k] if (n,k) in base else old(n,k)
    inputs = read(BASE/'candidate/sources.json')
    updates = list(changes(previous))
    assert len(updates) == len(set((n,k) for n,k,_ in updates))
    import hashlib
    delta = {}
    for n,k,data in updates:
        raw = previous(n,k)
        assert data != raw and hashlib.sha256(raw).hexdigest() == inputs[n][k], (n,k)
        delta.setdefault(n,{})[k] = hashlib.sha256(data).hexdigest()
        base[n,k] = data
    write(C/'r53.json',delta)
    for (n,k),data in base.items():
        yield n,k,data


if __name__ == '__main__':
    b.lease()
    task = sys.argv[1]
    if task == 'stage':
        q = read(BASE/'candidate/qualification.json')
        assert q['passed'] and q['rom'] == digest(ROOT/'Playtest'/q['release'])
        assert digest(ROOT/'src/InputDelay.asm') == digest(ROOT/'smashremix/src/InputDelay.asm')
    if task in ('build','export'):
        import moves
        roster.original = moves.changes
        moves.changes = overlay
    if task == 'check':
        import fixtures
        fixtures.install(sys.argv[2])
    if task == 'six':
        roster.six(D)
    else:
        parent.main(__file__,before_assemble=roster.prepare_cpu)
