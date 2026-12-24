"""Account for the old native jump parent the D4 viewer skipped."""
from review import *
from scripts.subzero.rotation_cubic_v1 import FT
def previous(folder):
    d=OUT/'D4'
    if not (d/'index.html').exists():return None
    cfg=json.loads((d/'index.html').read_text('utf8').split('const cfg=',1)[1].split(', draw=study(cfg)',1)[0])
    old=cfg['actors'][0]
    receipt=read(d/'build.json')
    from tests.test_css_preview_runtime import CssRom
    from tests.css_native_files import compiled_file_table
    from tests.blitz_mips import symbols
    rom=next(d.glob('*.z64'))
    assert receipt['sha256']==sha(rom)
    image=CssRom(rom)
    L=symbols(d/'logfile.log')
    base=L['Character.DRAGONITE_character_struct']
    table=compiled_file_table(image)
    for index,name in [(0x17,'JUMP_B'),(0x19,'AIR_JUMP_B')]:
        motion=image.word(0x80128DD8+index*20)>>22
        param=image.word(base+0x64)+motion*12
        assert image.word(param+8)==0x80000001
        blob=bytes(table[image.word(param)].extract('data'))
        slot=old['clips'][name]
        w=np.frombuffer(base64.b64decode(slot['world']),np.float32).reshape(-1,25,3,4).copy()
        samples=FT.simulate16(blob,target(blob,0),len(w))[0]
        assert len(samples)==len(w)
        for i,row in enumerate(samples):
            m=rz(row.get(2,0))@ry(row.get(1,0))@rx(row.get(0,0))
            w[i]=m@w[i]
            w[i,:,:,3]+=[row.get(k,0) for k in (4,5,6)]
        # Show orientation at the same height. Native travel isn't rendered.
        # Recenter the old root about its hips to keep the full flip on screen.
        if name=='AIR_JUMP_B':
            w[:,:,:,3]+=(np.array([0,400,0])-w[:,1,:,3])[:,None]
        slot['world']=b64(w)
    prior=dict(actors=[old],spell=cfg['spell'],origins=cfg['origins'])
    return prior
if __name__=='__main__':
    lease()
    out=OUT/'draft'
    out.mkdir(exist_ok=True)
    prev=previous(out)
    if prev:write(out/'prior.json',prev)
    names=['RAGE_GROUND','BEAM_GROUND','AIR_JUMP_B','USP_GROUND','LANDING_SPECIAL']
    write(out/'actor.json',actor(clips={s:decode(s) for s in names}))
