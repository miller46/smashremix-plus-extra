"""Offline checks against the compiled Clippy package and native hook targets."""
from pathlib import Path
import hashlib,json,os,re,struct,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from tests.test_css_preview_runtime import CssRom
from tests.css_native_files import compiled_file_table,compiled_fighter_count
from tests.blitz_mips import Mips,STACK,symbols

HOOKS={
    'tornado_hit_sfx_':(0x5b06c,3),'airplane_hit_fgm_':(0xe310c,2),
    'airplane_spawn_':(0xd092c,3),'airplane_destroy_':(0xe2a4c,2),
    'sheet_set_modelpart_':(0x64470,2),'sheet_reset_modelparts_':(0x646cc,2),
    'note_float_':(0xbe190,2),'kirby_airplane_spawn_':(0xd149c,3)
}


def callbacks(image,labels,kind,count):
    label=lambda n:labels['Clippy.'+n]
    actor,fp,weapon,wp=0x81000000,0x81000100,0x81002000,0x81002200
    flags=label('kirby_airplane_out')
    def setup(fighter):
        cpu=Mips(image)
        cpu.map(actor,bytes(0x3000))
        cpu.map(flags,bytes(4))
        cpu.write(actor+0x84,fp)
        cpu.write(fp+8,fighter)
        cpu.write(fp+4,actor)
        cpu.write(weapon+0x84,wp)
        return cpu

    # Determine the assembler's symbolic fireball index from the first
    # li instruction(s). Check its use at all three dispatch points.
    first=label('airplane_spawn_')
    inst=image.word(first)
    if inst>>16==0x3c01:
        index=((inst&65535)<<16)|(image.word(first+4)&65535)
    else:
        assert inst>>16 in (0x3401,0x2401),hex(inst)
        index=inst&65535
    assert index!=0
    changes=[]
    jkirby=image.fighter_id(labels['Character.JKIRBY_character_struct'])
    for i in range(count):
        c=setup(i)
        c.write(fp+0x9c0,1,1)
        c.traps[label('sheet_set_modelpart_._original')]=lambda t:changes.append((i,t.r[5],t.r[6]))
        c.run(label('sheet_reapply_'),a0=actor)
        assert c.r[29]==STACK
        if i!=kind:
            c.run(label('note_float_'),a0=actor,stop_at=label('note_float_._original'))
            assert c.pc==label('note_float_._original') and c.r[29]==STACK
        c.r[3]=wp
        c.write(wp+8,actor)
        sound=0x801686d4 if i==kind else labels['Fireball.hit_effect_']
        c.run(label('airplane_hit_fgm_'),stop_at=sound)
        assert c.pc==sound
        if i in (8,jkirby):
            c.write(fp+0xadc,kind)
            c.run(label('airplane_hit_fgm_'),stop_at=0x801686d4)
            assert c.pc==0x801686d4
        c.r[16],c.r[17]=actor,fp
        c.traps[labels['Japan.japanese_sfx_']]=lambda t:t.r.__setitem__(4,0x111)
        for action in (0xbe,0xe3,0xe4):
            c.write(fp+0x24,action)
            c.run(label('tornado_hit_sfx_'),a0=0x999)
            assert c.r[4]==(0x11c if i==kind and action!=0xbe else 0x111)
            assert c.r[29]==STACK
    assert changes==[(kind,6,13)],changes
    falls=[]
    for land,accelerate,vy,expected in [(1,0,0,-.02),(1,0,-4,-.45),(1,0,-42,-44),
                                        (0,0,-4,-6),(1,1,-4,-6)]:
        c=setup(kind)
        c.write(fp+0xb20,land)
        c.write(fp+0xb2c,accelerate)
        c.float_at(fp+0x4c,vy)
        c.traps[label('note_float_._original')]=lambda t:t.float_at(fp+0x4c,vy-2)
        c.run(label('note_float_'),a0=actor)
        got=c.float_at(fp+0x4c)
        assert abs(got-expected)<1e-5 and c.r[29]==STACK
        falls.append([land,accelerate,vy,got])
    rows=[]
    for fighter in (kind,8,jkirby):
        kirby=fighter!=kind
        for port in range(4):
            c=setup(fighter)
            c.write(fp+13,port,1)
            flag=flags+port if kirby else fp+0x9c0
            spawn=label(('kirby_' if kirby else '')+'airplane_spawn_')
            target=0x801687a0
            c.traps[target]=lambda t:t.r.__setitem__(2,0)
            c.traps[label('sheet_set_modelpart_._original')]=lambda t:t.write(fp+0x981,t.r[6],1)
            def launch(k):
                c.r[6]=k
                c.run(spawn,a0=actor)
                assert c.r[29]==STACK
            launch(index)
            assert not c.read(flag,1) and not c.read(wp+0x2a8)
            c.traps[target]=lambda t:t.r.__setitem__(2,weapon)
            launch(0)
            assert c.r[2]==weapon and not c.read(flag,1) and not c.read(wp+0x2a8)
            c.write(wp+0x29c,index)
            launch(index)
            assert c.read(flag,1)==1 and c.read(wp+0x2a4)==actor and c.read(wp+0x2a8)
            if kirby:assert c.read(flags)==1<<(24-8*port)
            else:assert c.read(fp+0x981,1)==13
            calls=len(c.calls)
            launch(index)
            assert len(c.calls)==calls and c.read(flag,1)==1
            c.run(label('airplane_destroy_'),a0=weapon,stop_at=label('airplane_destroy_._original'))
            assert c.pc==label('airplane_destroy_._original') and c.r[29]==STACK
            assert not c.read(flag,1) and not c.read(wp+0x2a8)
            if not kirby:assert c.read(fp+0x981,1)==0
            rows.append([fighter,port])
    return dict(fighters=count,sheet_changes=changes,airplane_index=index,release_cases=rows,
                falls=falls,sound_cases=4*count+2)


def verify(work,out,count,expected_id=0x53):
    remote=work==out
    r=out/'ssb64asm_extra.z64'
    s=out/('logfile.log' if remote else 'symbols.log')
    f=work/'src/File.asm' if remote else out/'File.asm'
    p=work/'extra_characters/Clippy'
    image=CssRom(r)
    sha=hashlib.sha256(image.data).hexdigest()
    labels=symbols(s)
    assert compiled_fighter_count(labels)==count
    layout=json.loads((work/'build/sram-layout.json').read_bytes())
    assert layout['profile']=='banked96' and layout['identity_subject']['fighter_slots']==count
    ids=dict(re.findall(r'^([A-Z0-9_]+) ID: (0x[0-9A-Fa-f]+)',(out/'output.log').read_text(errors='replace'),re.M))
    base=labels['Character.CLIPPY_character_struct']
    kind=image.fighter_id(base)
    assert kind==int(ids['CLIPPY'],16)==expected_id
    table=compiled_file_table(image)
    def file(i):return bytes(table[i].extract('data'))
    for off,key in [(0,'main.bin'),(12,'character.bin')]:
        assert file(image.word(base+off))==(work/'build/extra_characters/Clippy'/key).read_bytes()
    aliases=re.findall(r'constant CLIPPY_ANIM_(\w+)\(0x([a-fA-F0-9]+)\)',f.read_text())
    bank={p.stem.upper():p for p in (p/'animations').glob('*.bin')}
    assert len(aliases)==len(bank)==len(dict(aliases))==48
    for name,n in aliases:
        assert file(int(n,16))==bank[name].read_bytes(),name
    hooks={}
    for n,(pos,op) in HOOKS.items():
        instr=struct.unpack_from('>I',image.data,pos)[0]
        target=labels['Clippy.'+n]
        assert instr>>26==op and (instr<<2&0xfffffff)|0x80000000==target,n
        hooks[n]=[hex(pos),hex(target)]
    print('Compiled',hex(kind),count,len(aliases),len(hooks),sha,flush=True)
    results=callbacks(image,labels,kind,count)
    return dict(rom=sha,passed=True,kind=hex(kind),slots=count,animations=len(bank),hooks=hooks,
                sram=layout['identity_u64'],callbacks=results)


if __name__=='__main__':
    assert __debug__ and os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    work=Path(sys.argv[1])
    out=Path(sys.argv[2])
    boot=ROOT/'artifacts/near-completion-full29-20261213-r8-v5/candidate/full_roster_boot_check.py'
    ns=dict(__name__='boot',__file__=str(boot))
    exec(compile(boot.read_text(),str(boot),'exec'),ns)
    ns['ROOT']=work
    result=ns['audit'](work/'ssb64asm_extra.z64',work/'logfile.log')
    (out/'boot.json').write_text(json.dumps(result,indent=2))
    assert result['offline_boot_checks_passed']
    probe=verify(work,work,127)
    assert probe['rom']==result['rom_sha256']
    (out/'clippy.json').write_text(json.dumps(probe,indent=2))
    print('Passed remote boot and Clippy callbacks')
