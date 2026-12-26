"""Promote a qualified Clippy build without replacing the parent image."""
from roster import A,ROOT,R51,D,C,ROM,NAME,W,TREE,read,write,digest,b,E
import shutil


def promote():
    b.lease()
    b.delay()
    build=read(C/'build.json')
    parent=read(C/'parent.json')
    sha=build['rom_sha256']
    assert sha==digest(C/ROM)
    prior=A/parent['folder']/'candidate'
    q=read(prior/'qualification.json')
    assert q['passed'] and q['rom']==parent['rom']==digest(ROOT/'Playtest'/q['release'])
    assert q['rom']==digest(prior/ROM)
    gates=read(R51/'candidate/qualification.json')['gates']+['clippy','scene']
    assert len(set(gates))==len(gates)==35
    for key in gates:
        assert (C/(key+'.ok')).read_text()==sha,key
    for name,key in [('symbols.log','symbols'),('sources.json','inputs'),('File.asm','file_definitions')]:
        assert digest(C/name)==build[key+'_sha256']
    packages=read(C/'sources.json')
    assert len(packages)==36 and parent['tree']==TREE and len(packages['Clippy'])==72
    assert {n:p for n,p in packages.items() if n!='Clippy'}==read(prior/'sources.json')
    for name,files in packages.items():
        disk=b.inventory(E/name)
        assert all(files.get(path)==value for path,value in disk.items())
        assert all(rel in disk or rel.endswith(('.blend','.json')) for rel in files)
    ids={n:build['packages'][n.upper()] for n in packages}
    assert ids['Clippy']=='0x53'
    for name,old in q['extras'].items():
        number=int(old,16)
        assert int(ids[name],16)==number+(number>=0x53)
    boot=read(C/'boot.json')
    assert boot['offline_boot_checks_passed'] and boot['rom_sha256']==sha
    layout=read(C/'sram-layout.json')
    assert layout==read(W/'build/sram-layout.json')
    assert layout['profile']=='banked96' and layout['identity_subject']['fighter_slots']==133
    assert layout['identity_SHA256']!=q['save_layout']
    assert len(read(C/'dispatch.json')['slots'])==133 and not read(C/'dispatch.json')['affected']
    assert len(read(C/'tag.json')['rows'])==11 and all(t['completed'] for t in read(C/'tag.json')['rows'])
    assert read(C/'payloads.json')['animations']['Clippy']==48
    for n in ('clippy','scene'):
        data=read(C/(n+'.json'))
        assert data['passed'] and data['rom']==sha
    order=read(C/'portraits.json')['bonus_order']
    assert len(order)==41 and set(order)==set(q['bonus_order'])|{'CLIPPY'}
    assert [n for n in sorted(order,key=order.get) if n!='CLIPPY']==sorted(q['bonus_order'],key=q['bonus_order'].get)
    receipt=dict(passed=True,version='C01',release=NAME,rom=sha,bytes=(C/ROM).stat().st_size,
                 parent=parent['rom'],source_tree=TREE,extras=ids,fighter_slots=133,gates=gates,
                 save_layout=layout['identity_SHA256'],sram_identity=layout['identity_u64'],
                 bonus_order=order,manual_emulator=None,manual_N64=None)
    target=ROOT/'Playtest'/NAME
    tmp=target.with_suffix('.partial')
    if not target.exists():
        with tmp.open('xb') as stream,(C/ROM).open('rb') as src:shutil.copyfileobj(src,stream)
        assert digest(tmp)==sha
        tmp.rename(target)
    assert digest(target)==sha
    write(C/'qualification.json',receipt)
    print(target,sha,ids['Clippy'],order['CLIPPY'],layout['identity_u64'])


if __name__=='__main__':promote()
