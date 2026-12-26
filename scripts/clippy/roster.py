"""Build Clippy on the qualified R51 source set, in isolation."""
from pathlib import Path
import subprocess as sp, sys, time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'polish_r51'))
import run as parent
from run import A, ROOT, ROM, b, m, rebuild, read, write, digest

D=parent.D=m.DEST=b.DEST=A/'clippy-c01'
W=parent.W=m.W=b.W=D/'workspace'
C=parent.C=m.OUT=b.OUT=D/'candidate'
E=parent.E=W/'extra_characters'
NAME=parent.NAME=m.RELEASE=b.RELEASE='EXTRA36-20261226C01-CLIPPY-SRAM96.z64'
PR='a58d020b2f148a30bbfb858cf60de18d368b0ab4'
TREE='af4927d71fd76516e998bbb5319a0ee667e98bf9'
R51=A/'polish-r51'


def package():
    # Materialize the exact blobs even with core.autocrlf enabled.
    def git(*args):
        return sp.check_output(['git',*args],cwd=ROOT,text=True).strip()
    rev='HEAD'
    prefix='extra_characters/Clippy'
    assert git('rev-parse',rev+':'+prefix)==TREE
    files=git('ls-tree','-r','--name-only',rev,'--',prefix).splitlines()
    assert len(files)==72
    with rebuild.blobs(ROOT,rev) as blob:
        for name in files:
            path=W/name
            assert path.resolve().is_relative_to(E/'Clippy')
            path.parent.mkdir(exist_ok=True,parents=True)
            with path.open('xb') as dest:
                dest.write(blob(name))
    return b.inventory(E/'Clippy')


def stage():
    # The qualified local build holds the matched R51 overlay. Never
    # take partially exported fighters from the development checkout.
    base=R51
    prev=base/'candidate'
    q=read(prev/'qualification.json')
    assert q['passed'] and len(q['extras'])==35
    assert q['rom']=='c9ef32a79efce6a32b0357d88b1b73e6bbcb5d612993d06eccc4a363e4b8df26'
    assert q['rom']==digest(prev/ROM)==digest(ROOT/'Playtest'/q['release'])
    assert digest(prev/'sources.json')==read(prev/'build.json')['inputs_sha256']
    print('Base',q['release'],q['rom'],flush=True)
    m.prepare()
    inputs=read(C/'sources.json')
    matched=read(prev/'sources.json')
    assert inputs.keys()==matched.keys()
    delta={}
    for fighter,files in matched.items():
        assert set(inputs[fighter])<=set(files)
        for key,sha in files.items():
            if inputs[fighter].get(key)==sha:continue
            src=base/'workspace/extra_characters'/fighter/key
            assert digest(src)==sha
            m.fresh(E/fighter/key,src.read_bytes())
            delta.setdefault(fighter,{})[key]=sha
    matched['Clippy']=delta['Clippy']=package()
    write(C/'sources.json',matched)
    write(C/'changed.json',delta)
    write(C/'parent.json',dict(folder=base.name,rom=q['rom'],release=q['release'],pr=PR,tree=TREE))
    # The PR supplies an 8x10 stock graphic and no 32x32 portrait. Pack
    # its pixels at integer scale into Roy's adjacent flash tile. The
    # flash hook below routes both selections to the existing white tile.
    path=W/'smashremix_extra/character/processor.py'
    marker='        elif character_folder in ("Gyarados","Rodman"):'
    m.change(path,marker,'''        elif character_folder == "Clippy":
            from smashremix_extra.image_appender import rgba5551, interleave
            art,w,h=get_image_data("extra_characters/Clippy/stock_icon_0.png")
            assert (w,h)==(8,10)
            pixels=[art[(y-1)//3*8+(x-4)//3] if 4<=x<28 and 1<=y<31 else (0,0,0,0)
                    for y in range(32) for x in range(32)]
            bitmap=rgba5551(pixels)
            interleave(bitmap,32)
            p=Path("scripts/0A05.bin")
            buf=bytearray(p.read_bytes())
            ref=0x2d838
            assert struct.unpack_from(">HH",buf,ref-16)==(32,32)
            assert 4*struct.unpack_from(">H",buf,ref-6)[0]==ref-0x810
            buf[ref-0x810:ref-0x10]=bitmap
            p.write_bytes(buf)
            portrait_texture=hex(ref)
'''+marker)


def configure():
    # Keep the R50 runtime patch and input hashes. Change the census
    # expectations at their original call sites.
    adapt=m.adapt
    def counts(module,name,changes):
        changes=dict(changes)
        if module==b and name=='append':
            assert changes['==131']=='==132'
            changes['==131']='==133'
        if module==b and name=='assemble':
            assert changes['==34']=='==35'
            changes['==34']='==36'
        return adapt(module,name,changes)
    m.OLD=D/'overrides'
    m.adapt=counts
    try:
        m.configure()
    finally:
        m.adapt=adapt
    b.stage=rebuild.stage


def install():
    b.remap()
    b.portrait_flash()
    b.unsigned_slots()
    runtime()


def runtime():
    from unittest.mock import patch
    # Clippy inserts 53 file IDs ahead of Cloud's first asset. These
    # hashes cover exactly +53 on 14 stage and 23 Tag Team references,
    # and Clippy's one additional Mario preload. R50 pins stay unchanged.
    def pins(path):
        data=read(path)
        if path==m.HERE/'pinned.json':
            data.update({
                'src/Stages.asm':[
                    '0c6d43c111f83492c8b6fafdc8679ffe2fe98491de27d1d89a98de042276ec04',
                    '0120dca7374fb70289d31040c149ad4e964fe43d7d2bd225db464a48ab3e0a40'],
                'src/TagTeam.asm':[
                    '70a0ffe1718c1c30ba9159952423ef7966d2eb73f5a0164b7eacfe5bf450de22',
                    '5cd9d444075dbb83f343187bc097b9f33f614821c4f5b44c2b9325a72bbbcf0d']})
        return data
    m.adapt(m,'install',{'    b.remap()\n    b.portrait_flash()\n    b.unsigned_slots()\n':''})
    with patch.object(m,'read',pins):
        m.install()
    # Carry the separately replayed 24-entry CPU selector into this
    # candidate. Keep the 35-fighter donor and its test workspace intact.
    from scripts.cpu_attack_slots import install as cpu
    cpu.install(W)
    assert digest(W/'src/AI.asm')==cpu.FIXED
    f=W/'src/CharacterSelect.asm'
    marker='        li      t3, 0x2E090'
    m.change(f,marker,'''        li      t3, 0x2CFD8
        beq     t2, t3, _shared
        nop
        li      t3, 0x2D838
        beq     t2, t3, _shared
        nop
'''+marker)


def suite(keys):
    sha=read(C/'build.json')['rom_sha256']
    assert digest(C/ROM)==sha
    failures=[]
    for key in keys:
        marker=C/(key+'.ok')
        if marker.exists() and marker.read_text()==sha:continue
        print(time.ctime(),key,flush=True)
        with (D/(key+'-test.log')).open('ab') as log:
            result=sp.run([sys.executable,'-B','-u',__file__,'check',key],cwd=ROOT,
                          stdout=log,stderr=sp.STDOUT,timeout=1800)
        if result.returncode or not marker.exists() or marker.read_text()!=sha:
            failures.append(key)
            print('FAILED',key,flush=True)
    if failures:raise SystemExit(str(failures))


def main():
    b.lease()
    task,*keys=sys.argv[1:]
    if task in ('stage','append','install','assemble','build'):
        configure()
        for k,action in [('stage',stage),('append',b.append),('install',install),('assemble',b.assemble)]:
            if task in ('build',k):
                print(k,flush=True)
                action()
    elif task=='suite':
        gates=read(R51/'candidate/qualification.json')['gates']
        suite(keys or ['clippy','boot','portraits','payloads','tag','scene',*gates])
    elif task=='check':
        from scripts.clippy import checks
        checks.check(keys[0])
    else:
        raise ValueError(task)


if __name__=='__main__':main()
