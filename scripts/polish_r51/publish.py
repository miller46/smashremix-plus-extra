"""Promote exactly the tested local image. Leave the R50 image untouched."""
import re,shutil
from run import ROOT,ROM,D,C,PREV,NAME,read,write,digest,b,rebuild
import run

b.lease()
b.delay()
q=read(PREV/'qualification.json')
assert digest(ROOT/'Playtest'/q['release'])==q['rom']==rebuild.CARTRIDGE
meta=read(C/'build.json')
sha=meta['rom_sha256']
assert sha==digest(C/ROM)
for file,key in [('sources.json','inputs'),('symbols.log','symbols'),('File.asm','file_definitions')]:
    assert digest(C/file)==meta[key+'_sha256']
packages=read(C/'sources.json')
assert {n:meta['packages'][n.upper()] for n in packages}==q['extras']
delta=read(C/'changed.json')
# Use the portable inventory, which omits Blender backups and older
# audit outputs that are present in the workstation's original R50 log.
before=read(D/'baseline/sources.json')
pins={}
for line in (rebuild.HERE/'inputs.tsv').read_text(encoding='utf8').splitlines():
    expected,key,_=line.split('\t')
    if key.startswith('extra_characters/'):
        _,n,rel=key.split('/',2)
        pins.setdefault(n,{})[rel]=expected
assert before==pins
for name,files in packages.items():
    assert {k:v for k,v in files.items() if v!=before[name].get(k)}==delta.get(name,{})
    assert set(files)>=set(before[name])
    assert all(files[k]==v for k,v in b.inventory(b.W/'extra_characters'/name).items())
sram=read(C/'sram-layout.json')
assert sram['identity_subject']['fighter_slots']==132 and sram['profile']=='banked96'
assert sram['identity_SHA256']==q['save_layout']
gates=q['gates']+q['incoming_tests']+['polish','motion','recovery','jab']
for key in gates:
    assert (C/(key+'.ok')).read_text()==sha,key
assert read(C/'boot.json')['offline_boot_checks_passed']
assert read(C/'boot.json')['rom_sha256']==sha
assert re.search(r'^Ran 81 tests in .*\n\s*OK$',(C/'regressions.log').read_text(),re.M)
assert read(C/'landing.json')['rom']==read(C/'sprites.json')['rom_sha256']==sha
assert read(D/'after.json')['sha256']==read(D/'pressure.json')['sha256']==sha
assert read(C/'queues.json')['sha256']==sha
assert read(C/'portraits.json')['bonus_order']==q['bonus_order']
assert len(read(C/'dispatch.json')['slots'])==132 and not read(C/'dispatch.json')['affected']
assert len(read(C/'tag.json')['rows'])==9
assert all(t['completed'] for t in read(C/'tag.json')['rows'])
assert all(t['fighters']==129 and not t['misses'] for t in read(D/'Dragonite/reach.json')['tests'].values())
assert read(C/'Scorpion-jump-back.json')['passed'] and read(C/'Skellington-throws.json')['passed']
assert all(not x['misses'] for x in read(C/'recovery.json')['results']['running'].values())
assert all(max(x)>=7 for x in read(C/'jab.json')['results']['damage'])
result=dict(passed=True,version='R51',rom=sha,release=NAME,parent=q['rom'],fighter_slots=132,
            extras=q['extras'],gates=gates,save_layout=sram['identity_SHA256'],sram_identity=sram['identity_u64'],
            changed=delta,bonus_order=q['bonus_order'],manual_emulator=None,manual_N64=None,
            achilles_missing=read(C/'achilles-cues.json')['missing'])
if getattr(run,'release_review',None):
    run.release_review(result)
target=ROOT/'Playtest'/NAME
temp=target.with_suffix('.partial')
assert not target.exists() and not temp.exists()
shutil.copyfile(C/ROM,temp)
assert digest(temp)==sha
temp.rename(target)
write(C/'qualification.json',result)
print(target,sha)
