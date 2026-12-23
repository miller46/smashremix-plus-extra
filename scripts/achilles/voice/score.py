"""A09 actor cues in native 60 Hz time. One utterance per gesture."""
from pathlib import Path
import re
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OUT=ROOT/'artifacts/achilles/redesign/voice'
PREVIOUS=OUT.parent/'polish'
PARENT=PREVIOUS/'workspace/extra_characters/Achilles'
DEST=OUT/'workspace/extra_characters/Achilles'
# The native damage path owns pain, lift and KO sounds.
ATTR={
    # The second death slot plays simultaneously. Leave it at NONE.
    'death_fgm':(0xb4,'defeat'),
    'star_ko_fgm':(0xb8,'fall'),'damaged_fgm':(0xba,'hurt'),
    'attack_sfx_1':(0xbc,'cut'),'attack_sfx_2':(0xbe,'thrust'),
    'attack_sfx_3':(0xc0,'effort'),'heavy_lift_fgm':(0xe8,'lift')}
# Each key refers to the source action in the matched A08 scene.
# VOICE_2 is interrupted by an ordinary action change. VOICE can carry
# the last syllable through recovery and still stops on taking damage.
CUES={}
def cue(file,slot,t,voice,kind='VOICE_2'):
    assert slot not in CUES
    CUES[slot]=dict(file=file+'.asm',frame=t,voice=voice,kind=kind)
for slot,t,voice in [('WIN_1',24,'roar'),('WIN_2',29,'challenge'),('WIN_3',25,'myrmidons')]:
    cue('AchillesIdentity',slot,t,voice,'SFX')
cue('AchillesIdentity','TAUNT',51,'come','VOICE')
cue('attacks_data','DASH_ATTACK',4,'cut')
for name in ['FSMASH_HIGH','FSMASH_MID_HIGH','FSMASH','FSMASH_MID_LOW','FSMASH_LOW']:
    cue('combat_data',name,7,'thrust')
for name,t,voice in [('USMASH',6,'rise'),('DSMASH',6,'effort'),('FAIR',8,'cut'),('DAIR',6,'thrust')]:
    cue('combat_data',name,t,voice)
for where in ('GROUND','AIR'):
    cue('moves_data','SPEAR_FURY_'+where,0,'finish','VOICE')
    cue('moves_data','SHIELD_REACT_'+where,0,'back','VOICE')
    cue('recovery_data','USP_'+where,3,'rise')
cue('recovery_data','THROW_F',4,'effort')
cue('recovery_data','THROW_B',4,'now','VOICE')

def command(row):
    return f"    Moveset.{row['kind']}(AchillesAudio.FGM.{row['voice'].upper()})"

def script(filename,bank):
    text=(PARENT/filename).read_text(encoding='ascii')
    # Insert beside an existing event. Never split waits or retime hitboxes.
    for slot,row in CUES.items():
        if filename!=row['file'] or row['voice'] not in bank:continue
        if slot.startswith('WIN_'):
            mark=f'File.ACHILLES_ANIM_{slot}, AchillesIdentity.quiet, 1)'
            assert text.count(mark)==1
            text=text.replace(mark,mark.replace('quiet',slot.lower()))
            moves=f"    {slot.lower()}:\n    Moveset.AFTER({row['frame']})\n{command(row)}\n    Moveset.END()\n"
            text=text.replace('    quiet:\n',moves+'    quiet:\n')
            continue
        label='    '+slot.lower()+':\n'
        assert text.count(label)==1,slot
        lead,block=text.split(label)
        t=0
        offset=0
        for line in block.splitlines(keepends=True):
            if t==row['frame']:break
            wait=re.fullmatch(r'Moveset\.(WAIT|AFTER)\((\d+)\)',line.strip())
            if wait:t=(t if wait[1]=='WAIT' else 0)+int(wait[2])
            assert 'Moveset.END()' not in line and t<=row['frame'],(slot,line)
            offset+=len(line)
        assert t==row['frame']
        text=lead+label+block[:offset]+command(row)+'\n'+block[offset:]
    return text

# Pinned common action streams from the previous build. Values are
# (action IDs, entry, first byte after the script, voice position, old
# command, new cue). Loops need relocated targets. Sleep and stun should
# never repeat speech, so suppress only their inherited voice command.
COMMON={
    'jump':((0x18,0x19),0x1a0,0x1c8,0x1a0,0x44000161,'jump'),
    'tech':((0x51,),0x454,0x490,0x468,0x44000165,'effort'),
    'roll':((0x49,0x4a),0x490,0x4d0,0x4a4,0x44000165,'effort'),
    'quick':((0x5d,),0x5a8,0x628,0x5bc,0x44000161,'cut'),
    'slow':((0x5f,),0x630,0x69c,0x644,0x44000161,'thrust'),
    'break':((0x9e,),0xc7c,0xc94,0xc8c,0x4400015f,'hurt'),
    'stunned':((0xa4,),0xcd0,0xcf8,0xcd4,0x4400015e,None),
    'sleep':((0xa5,),0xd00,0xd20,0xd00,0x48000164,None)}
LOOPS={'break':(0xc44,0xc74),'stunned':(0xcd0,0xcf8),'sleep':(0xd00,0xd20)}
NAMES=sorted({v for _,v in ATTR.values()}|{r['voice'] for r in CUES.values()}|{'jump'})
SOURCES={r['file'] for r in CUES.values()}

if __name__=='__main__':
    import json
    routes=json.loads((PARENT/'animation_sources.json').read_bytes())['bindings']
    for slot,row in CUES.items():
        assert row['frame']<routes[slot]['duration_ticks'],slot
    for file in sorted(SOURCES):
        data=script(file,NAMES)
        print(file,data.count('AchillesAudio.FGM.'),'voice calls')
    print(len(CUES),'action cues,',len(ATTR),'native attributes')
