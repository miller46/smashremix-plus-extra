"""Install completed takes in the isolated A08 copy. Missing roles stay quiet."""
from score import *
import hashlib, json, os, struct, sys
sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
from scripts.build_bomberman_motion29 import digest, inventory
from tests.css_native_files import compiled_file_table
from tests.test_css_preview_runtime import CssRom
from tests.blitz_mips import symbols
from smashremix_extra.audio import vadpcm

def read(path):
    return json.loads(path.read_bytes())

def write(path,data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf8')

def native(rom,base):
    data=bytes(compiled_file_table(rom)[rom.word(base+4)].extract('data'))
    assert hashlib.sha256(data).hexdigest()=='38a29fd8db206e674c68c1ce1cf122703d185b6d6b67a10d264926d4d2534fda'
    return data

def common(file,bank):
    # Keep effects, intangibility, collision and waits word-for-word.
    lines=['// Local copies of common action events with fighter voice edits.',
           'scope AchillesReactions {','    OS.align(4)']
    bindings=[]
    def copy(start,end):
        for i in range(start,end,16):
            words=struct.iter_unpack('>I',file[i:min(i+16,end)])
            lines.append('    dw '+', '.join(f'0x{w:08X}' for w, in words))
    for tag,(actions,a,b,v,old,name) in COMMON.items():
        assert struct.unpack_from('>I',file,v)[0]==old
        lines.append(f'    actor_{tag}:')
        copy(a,v)
        if name in bank:
            lines.append(f'    Moveset.VOICE_2(AchillesAudio.FGM.{name.upper()})')
        copy(v+4,b)
        if tag in LOOPS:
            start,end=LOOPS[tag]
            for at in (b,end):
                op,ptr=struct.unpack_from('>II',file,at)
                assert op==0x90000000 and (ptr&65535)*4==start
            if start!=a:
                lines.append('    actor_break_loop:')
                copy(start,end)
                lines.append('    Moveset.GO_TO(AchillesReactions.actor_break_loop)')
            else:
                lines.append(f'    Moveset.GO_TO(AchillesReactions.actor_{tag})')
        for action in actions:
            bindings.append(f'Character.edit_action_parameters(ACHILLES, 0x{action:X}, -1, AchillesReactions.actor_{tag}, -1)')
    return '\n'.join([*lines,'}',*bindings,''])

def config(bank):
    aliases={name:f'{0x7fd0+i:04X}' for i,name in enumerate(NAMES) if name in bank}
    conf=(PARENT/'config.yaml').read_text().split('\n',1)[1].split('attributes:')[0]
    lines=['# Achilles A09. Winged spear.',conf.rstrip(),'attributes:']
    attrs=['death_fgm','death_fgm_2','star_ko_fgm','damaged_fgm',
           'attack_sfx_1','attack_sfx_2','attack_sfx_3','heavy_lift_fgm']
    for attr in attrs:
        name=ATTR.get(attr,(0,None))[1]
        lines.append(f'  {attr}: "{aliases.get(name,"02B7")}"')
    sounds={'announcer':'7FF0',**aliases}
    lines+=['sounds:',*(f'  "{i}": {name}' for name,i in sounds.items()),
            'announcer_fgm: "7FF0"','sounds_special:']
    for i in sounds.values():
        lines.append(f'  "{i}": '+ '{sample_rate: 16000, fgm_type: VOICE, reverb: 0, length: -1, loop: false}')
    return '\n'.join(lines)+'\n'

def pack(takes):
    bank={}
    for p in sorted(takes.glob('*.wav')):
        k=p.stem
        assert k in NAMES,k
        pcm,hz=vadpcm.read_wav(p)
        assert hz==16000 and 800<=len(pcm)<=32000 and 1000<max(map(abs,pcm))<32767,k
        pcm.extend([0]*(-len(pcm)%16))
        for slot,r in CUES.items():
            if slot.startswith('WIN_') and k==r['voice']:
                # In the ordinary solo result, pose starts at 120, name at 210.
                assert r['frame']+len(pcm)*60/hz<=86,(slot,'overlaps name')
        encoded=vadpcm.encode(pcm,hz)
        play,rate=vadpcm.decode_aifc(encoded)
        assert rate==hz and len(play)==len(pcm) and max(map(abs,play))<32767
        bank[k]=dict(wav_sha256=digest(p),samples=len(pcm),rate=hz,
                     sha256=hashlib.sha256(encoded).hexdigest())
        (DEST/'sounds'/(k+'.aifc')).write_bytes(encoded)
    return bank

def install():
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    previous=PREVIOUS/'A08'
    source=read(previous/'build.json')
    assert inventory(PARENT)==source['inputs']
    assert digest(previous/'ssb64asm_extra.z64')==source['sha256']
    rom=CssRom(previous/'ssb64asm_extra.z64')
    base=symbols(previous/'symbols.log')['Character.ACHILLES_character_struct']
    data=native(rom,base)
    bank=pack(OUT/'final')
    assert {p.stem for p in (DEST/'sounds').glob('*.aifc')}=={'announcer',*bank}
    main='scope AchillesAudio {\n}\n'+(PARENT/'main.asm').read_text().rstrip()+'\ninclude "./AchillesReactions.asm"\n'
    texts={'main.asm':main,'AchillesReactions.asm':common(data,bank),'config.yaml':config(bank),
           **{file:script(file,bank) for file in SOURCES}}
    for k,v in texts.items():
        if k in SOURCES and v==(PARENT/k).read_text():
            (DEST/k).write_bytes((PARENT/k).read_bytes())
        else:
            (DEST/k).write_bytes(v.encode('ascii'))
    routes=read(PARENT/'animation_sources.json')
    routes['schema']='achilles-voice-a09'
    for slot,r in CUES.items():
        binding=routes['bindings'][slot]
        assert r['frame']<binding['duration_ticks']
        if r['voice'] in bank:
            binding['actor_voice']=r
    write(DEST/'animation_sources.json',routes)
    (DEST/'README.md').write_bytes(b'''# Achilles A09
Keep this package together. The original A08 scene, bindings and announcer
are preserved. See docs/achilles-voice.md for the actor cue sheet and status.
''')
    manifest=read(PARENT/'source-manifest.json')
    files={k:v for k,v in inventory(DEST).items() if k!='source-manifest.json'}
    changed={k for k in files.keys()|manifest['files'].keys() if files.get(k)!=manifest['files'].get(k)}
    assert changed<={*texts,'README.md','animation_sources.json',*(f'sounds/{k}.aifc' for k in bank)},changed
    manifest.update(schema=routes['schema'],files=files,prior=digest(PARENT/'source-manifest.json'),
                    actor=dict(installed=bank,missing=sorted(set(NAMES)-bank.keys())))
    write(DEST/'source-manifest.json',manifest)
    print(len(files)+1,'matched inputs,',len(bank),'actor clips,',len(CUES),'planned action cues')
if __name__=='__main__':
    install()
