"""Build the R52 roster on the reproducible R51 overlay in its own workspace."""
from pathlib import Path
import sys, subprocess

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'polish_r51'))
import run as parent
from run import b,m,ROOT,A,ROM,read,write,digest

D = parent.D = b.DEST = m.DEST = A/'contact-r52-cpu'
W = parent.W = b.W = m.W = D/'workspace'
C = parent.C = b.OUT = m.OUT = D/'candidate'
E = parent.E = W/'extra_characters'
NAME = parent.NAME = b.RELEASE = m.RELEASE = 'EXTRA35-20261226R52-CONTACT-SRAM96.z64'
PREV = A/'polish-r51/candidate'


def overlay(old):
    from ghost import ghost,forward_air
    from strikes import strikes
    base = {(name,rel):data for name,rel,data in original(old)}
    def prior(n,k):
        return base[n,k] if (n,k) in base else old(n,k)
    updates = list(ghost(prior))+list(forward_air(prior))+list(strikes(prior))
    assert len(updates)==len(set((n,k) for n,k,_ in updates))
    for n,k,data in updates:
        assert prior(n,k)!=data,(n,k)
        base[n,k]=data
    for (name,rel),data in base.items():
        yield name,rel,data


def six(folder):
    subprocess.run([sys.executable,'-B','-u',HERE.parent/'contact_r49/scenes.py',
                    str(folder),'jab1','jab2','up'],cwd=ROOT,check=True)


def prepare_cpu(workspace):
    # Apply the verified CPU fix after all runtime patches in the private tree.
    sys.path.insert(0,str(ROOT))
    from scripts.cpu_attack_slots.install import install,FIXED
    install(workspace)
    assert digest(workspace/'src/AI.asm')==FIXED


if __name__=='__main__':
    b.lease()
    task=sys.argv[1]
    if task in ('build','export'):
        import moves
        original=moves.changes
        moves.changes=overlay
    if task=='six':
        six(D)
    elif task=='suite':
        if not (C/'changed.json').exists() or 'moveset/FORWARD_AERIAL.bin' not in read(C/'changed.json')['Gengar']:
            raise SystemExit('Rebuild with the forward-air contact revision before qualification.')
        parent.main(__file__)
    elif task=='review':
        import gallery
        gallery.render(E,D)
    elif task=='publish':
        if read(C/'build.json')['rom_sha256'].startswith('633dd28a'):
            raise SystemExit('Superseded by the CPU repair. Keep this test candidate out of Playtest.')
        import report,runpy
        parent.release_review=report.promote
        runpy.run_path(str(HERE.parent/'polish_r51/publish.py'),run_name='__main__')
    else:
        parent.main(__file__,before_assemble=prepare_cpu)
