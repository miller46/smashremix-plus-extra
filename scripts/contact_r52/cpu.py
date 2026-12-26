"""Replay the reported Ken freeze with R52's compiled CPU code and relocated tables."""
import hashlib,json,os,sys,struct
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from scripts.cpu_attack_slots import replay as r
from scripts.cpu_attack_slots.install import FIXED

D=ROOT/'artifacts/contact-r52-cpu'
C=D/'candidate'
ORIGINAL=ROOT/'artifacts/contact-r52-final/candidate'
ROM='ssb64asm_extra.z64'


def check():
    assert __debug__ and os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    assert hashlib.sha256((D/'workspace/src/AI.asm').read_bytes()).hexdigest()==FIXED
    info=json.loads((C/'build.json').read_bytes())
    data=(C/ROM).read_bytes()
    assert hashlib.sha256(data).hexdigest()==info['rom_sha256']
    labels=r.symbols(C/'symbols.log')
    ram=bytearray((r.CASE/'dfe40000.ram').read_bytes())
    assert hashlib.sha256(ram).hexdigest()=='3377cb7a0a03c94e9ccedd92f8802d88f1a540c87588709b61d0d207f51e08bf'
    # Use the R51 selector's known offsets, including the level-ten extension.
    # R52's fighter tables have moved, so load their addresses and bytes from R52.
    base_labels=r.symbols(r.PARENT/'symbols.log')
    for key in ['AI.command_table','AI.level_ten.weight_attack_options','AI.level_ten.skip_repeated_input_check',
                'Character.ai_behaviour.table','Character.lv10_ai_behaviour.table']:
        assert labels[key]==base_labels[key]
    original=(r.PARENT/ROM).read_bytes()
    assert hashlib.sha256(original).hexdigest()=='c9ef32a79efce6a32b0357d88b1b73e6bbcb5d612993d06eccc4a363e4b8df26'
    fixed=(r.CASE/'candidate/EXTRA35-R51K-CPU-TEST-SRAM96.z64').read_bytes()
    patches=r.compare(original,fixed,labels,ram)
    assert r.word(data,0x1040)==0x3c040440
    def off(ptr):
        if 0x80400000<=ptr<0x80680000:return ptr-0x80400000+0x4400000
        assert 0x80130000<=ptr<0x80190000,hex(ptr)
        return ptr-r.DELTA
    for start,end in [(r.SELECT,0x80134000),(labels['AI.level_ten.weight_attack_options'],
                                           labels['AI.level_ten.skip_repeated_input_check'])]:
        assert data[off(start):off(end)]==fixed[off(start):off(end)]
    assert all(data[off(addr)]==value for addr,value in patches.items())
    # When the earlier local contact candidate is available, reject *any*
    # difference beyond the 25 instruction bytes and its header checksum.
    byte_comparison=False
    if (ORIGINAL/ROM).exists():
        before=(ORIGINAL/ROM).read_bytes()
        assert hashlib.sha256(before).hexdigest()=='633dd28ae94df27604c6560d190a861509219587ece828f8ef34b4e69371133c'
        assert r.compare(before,data,labels,ram)==patches
        byte_comparison=True
    def load(ptr,size):
        start=off(ptr)
        ram[ptr-r.BASE:ptr-r.BASE+size]=data[start:start+size]
    pointers=set()
    for key in ('ai_behaviour','lv10_ai_behaviour'):
        ptr=labels['Character.'+key+'.table']
        load(ptr,132*4)
        pointers.update(struct.unpack_from('>132I',data,off(ptr)))
    for ptr in pointers-{0}:
        cursor=ptr
        for _ in range(2):
            for _ in range(25):
                cmd=r.word(data,off(cursor))
                cursor+=28
                if cmd==0xffffffff:break
                assert cmd<256
                load(labels['AI.command_table']+4*cmd,4)
            else:raise AssertionError('attack list exceeds 24 options')
        load(ptr,cursor-ptr)
    counts=r.attack_tables(ram,labels,132)
    assert counts['max_ground']==23 and counts['max_air']<=24
    print(counts,'exact byte comparison',byte_comparison,flush=True)
    results=[]
    for name in ('KEN','RYU'):
        fighter=int(info['packages'][name],16)
        cases=[(10,25),(9,3),(9,5)]
        if name=='RYU':cases.append((10,26))
        for level,steps in cases:
            test=r.replay(bytes(ram),labels,patches,fighter,level,steps,wide=steps==26)
            assert 'routine' in test and 'address' not in test
            print(name,level,test['command'],test['routine'],flush=True)
            results.append(test)
    assert len(results)==7
    record=dict(rom=info['rom_sha256'],ids=132,capacity=24,**counts,tests=results,
                compared_previous=byte_comparison,selector_bytes=len(patches),source=FIXED)
    (C/'cpu.json').write_text(json.dumps(record,indent=2))


if __name__=='__main__':check()
