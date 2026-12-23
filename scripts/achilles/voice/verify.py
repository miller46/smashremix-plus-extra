"""Compare common event streams, including relocated loops, and run native actions."""
from install import *
sys.path.insert(0,str(HERE.parent/'ground'))
import stage, check
from test_achilles_signatures import O,FP,HAND
from test_achilles_recovery import AchillesRecoveryCompiledTests
from test_scorpion_special_runtime import ScorpionRom

def load(folder):
    p=folder/'ssb64asm_extra.z64'
    assert digest(p)==read(folder/'build.json')['sha256']
    labels=symbols(folder/'symbols.log')
    base=labels['Character.ACHILLES_character_struct']
    image=CssRom(p)
    return image,labels,base

def action(im,base,act):
    idx=im.word(0x80128dd8+20*act)>>22
    return struct.unpack('>III',im.block(im.word(base+0x64)+12*idx,12))

def check_common():
    old,_,prior=load(PREVIOUS/'A08')
    data=native(old,prior)
    assert native(rom,base)==data
    changed={}
    for tag,(acts,a,b,v,oldvoice,name) in COMMON.items():
        address=labels['AchillesReactions.actor_'+tag]
        assert struct.unpack_from('>I',data,v)[0]==oldvoice
        for act in acts:
            f,cmd,flags=action(old,prior,act)
            if act==0x4a:
                op,ptr=struct.unpack_from('>II',data,cmd)
                assert (op,(ptr&65535)*4)==(0x90000000,a)
            else:
                assert cmd==a
            assert action(rom,base,act)==(f,address,flags),hex(act)
            changed[hex(act)]=dict(old_voice=hex(oldvoice&65535),script=hex(address),voice=name if name in bank else None)
        at=address+v-a
        assert rom.block(address,v-a)==data[a:v]
        if name in bank:
            assert rom.word(at)==0x48000000|ids[name]
            at+=4
        assert rom.block(at,b-v-4)==data[v+4:b]
        at+=b-v-4
        if tag in LOOPS:
            start,end=LOOPS[tag]
            target=address
            if start!=a:
                target=at
                assert rom.block(at,end-start)==data[start:end]
                at+=end-start
            assert (rom.word(at),rom.word(at+4))==(0x90000000,target)
    print('Matched original nonvoice events and loop targets for',len(changed),'actions',flush=True)
    return changed

def run_native():
    kit=AchillesRecoveryCompiledTests()
    kit.rom,kit.labels,kit.own_id,kit.package,kit.manifest=ScorpionRom(path),labels,own,DEST,check.info
    log={}
    for tag,(actions,_,_,_,_,name) in COMMON.items():
        for act in actions:
            c=kit.fixture()
            c.write(FP+0x198,action(rom,base,act)[2])
            for j in range(1,25):
                c.write(FP+0x8e8+j*4,HAND+0x100+j*0x50)
            sounds=[]
            hits=[]
            def sound(cpu):
                sounds.append((t,cpu.r[4]))
                cpu.r[2]=0
            c.traps[0x800e962c]=lambda cpu:None # model part update, no graphics loaded
            c.traps[0x80115630]=lambda cpu:None # controller rumble stop
            c.traps[0x800269c0]=sound
            c.traps[0x800eabdc]=lambda cpu:cpu.r.__setitem__(2,0)
            t=0
            c.r[4:7]=[O,act,0]
            c.traps[0x800e6f24](c)
            for t in range(1,131 if tag in LOOPS else 28):
                c.float_at(O+0x78,t)
                c.write(FP+0x1c,t)
                c.run(0x800e02a8,a0=O)
                count=sum(bool(c.read(FP+0x294+0xc4*j)) for j in range(4))
                if count:hits.append((t,count))
            if tag=='quick':assert hits==[(t,3) for t in range(4,8)],hits
            elif tag=='slow':assert hits==[(t,2) for t in range(9,15)],hits
            else:assert not hits
            assert not any(fgm in {0x15e,0x15f,0x161,0x164,0x165} for t,fgm in sounds)
            if tag in ('jump','roll','tech'):
                assert (0,dict(jump=0x54,roll=11,tech=17)[tag]) in sounds,sounds
            if name in bank:assert sounds.count((0,ids[name]))==1
            log[hex(act)]=dict(sounds=sounds,hits=hits,frames=t)
            print(hex(act),tag,sounds,len(hits),flush=True)
    return log

def dry_run():
    """Exercise the proposed event timings with a trap in memory, never in the ROM."""
    import yaml
    conf=yaml.safe_load(config(NAMES))
    aliases={v:int(k,16) for k,v in conf['sounds'].items()}
    assert set(aliases)=={'announcer',*NAMES}
    assert conf['attributes']['death_fgm_2']=='02B7'
    for attr,(_,name) in ATTR.items():
        assert int(conf['attributes'][attr],16)==aliases[name]
    kit=AchillesRecoveryCompiledTests()
    kit.rom,kit.labels,kit.own_id,kit.package,kit.manifest=ScorpionRom(path),labels,own,DEST,check.info
    text={f:script(f,NAMES) for f in SOURCES}
    assert sum(s.count('AchillesAudio.FGM.') for s in text.values())==len(CUES)
    log={}
    for slot,r in CUES.items():
        labels_in_source=text[r['file']].split('    '+slot.lower()+':\n')
        assert len(labels_in_source)==2
        code=labels_in_source[1].split('Moveset.END()',1)[0]
        assert code.count('AchillesAudio.FGM.')==1 and command(r) in code
        cue=aliases[r['voice']]
        # Extract waits and the proposed voice command. Other effects are
        # covered separately on the actual ROM, without any stand-in sounds.
        stream=[]
        for line in code.splitlines():
            wait=re.fullmatch(r'Moveset\.(WAIT|AFTER)\((\d+)\)',line.strip())
            if wait:stream.append((0x08000000 if wait[1]=='AFTER' else 0x04000000)|int(wait[2]))
            if line==command(r):
                stream.append(dict(VOICE=0x44000000,VOICE_2=0x48000000,SFX=0x38000000)[r['kind']]|cue)
                break
        c=kit.fixture()
        addr,handle=0x81810000,0x81811000
        c.map(addr,b''.join(struct.pack('>I',w) for w in stream+[0]))
        c.map(handle,bytes(0x80))
        c.write(handle+0x26,cue,2)
        heard=[]
        def request(cpu):
            heard.append((t,cpu.r[4]))
            cpu.r[2]=handle
        c.traps[0x800269c0]=request
        c.float_at(FP+0x868,1.)
        c.write(FP+0x86c,addr)
        for t in range(r['frame']+3):
            c.float_at(O+0x78,t)
            c.write(FP+0x1c,t)
            c.run(0x800e02a8,a0=O)
        assert heard==[(r['frame'],cue)],(slot,heard)
        if r['kind']!='SFX':
            off=FP+(0xa18 if r['kind']=='VOICE' else 0xa20)
            assert (c.read(off),c.read(off+4,2))==(handle,cue),slot
        log[slot]=r
    print('Dry run only, no playback:',len(log),'actor cues and',len(ATTR),'attribute aliases')
    return log

def routing():
    main=bytes(compiled_file_table(rom)[rom.word(base)].extract('data'))
    attrs=rom.word(base+0x60)
    for offset,name in [*ATTR.values(),(0xb6,None)]:
        assert struct.unpack_from('>H',main,attrs+offset)[0]==ids.get(name,0x2b7)
    fgm=struct.unpack('>H',rom.block(labels['CharacterSelect.fgm_table']+own*2,2))[0]
    assert fgm>0x500
    assert fgm==rom.word(labels['Character.winner_fgm.table']+own*4)
    assert (DEST/'sounds/announcer.aifc').read_bytes()==(PARENT/'sounds/announcer.aifc').read_bytes()
    for i in range(1,4):
        r=CUES[f'WIN_{i}']
        ptr=rom.word(rom.word(base+0x68)+i*12+4)
        if r['voice'] in bank:
            assert [rom.word(ptr+j) for j in (0,4,8)]==[0x08000000|r['frame'],0x38000000|ids[r['voice']],0]
        else:
            assert ptr==labels['AchillesIdentity.quiet'] and rom.word(ptr)==0
    return hex(fgm)

if __name__=='__main__':
    folder=OUT/sys.argv[1]
    path=folder/'ssb64asm_extra.z64'
    rom,labels,base=load(folder)
    own=rom.fighter_id(base)
    receipt=read(folder/'build.json')
    assert inventory(DEST)==receipt['inputs'] and own==int(receipt['id'],16)
    bank=check.info['actor']['installed']
    asm=(stage.WORK/'build/extra_characters/Achilles/main.asm').read_text()
    constants=dict(re.findall(r'constant (\w+)\(0x([0-9A-Fa-f]+)\)',asm))
    ids={k:int(constants[k.upper()],16) for k in bank}
    changed=check_common()
    fgm=routing()
    runs=run_native()
    write(folder/'voice.json',dict(sha256=receipt['sha256'],common=changed,runs=runs,
          actor=check.info['actor'],announcer=fgm,proposed_timing_dry_run=dry_run(),live=False))
    if 'full' in sys.argv:check.verify(folder)
