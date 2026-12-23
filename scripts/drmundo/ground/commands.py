"""Keep M05's damage and hit windows. Synchronize the blade and boot accents."""
from casebook import *
from collections import defaultdict
import re

def group(s):
    if s=='DASH_ATTACK':return 'Dash'
    return 'Combat' if 'SMASH' in s else 'Attacks'

def schedule(s,m):
    rows=defaultdict(list)
    def add(t,cmd):rows[t].append('Moveset.'+cmd)
    def sound(t,name):add(t,'SFX(MundoSounds.FGM.'+name+')')
    def dust(t,z):add(t,'CREATE_GFX(0,18,0,12,%d,16,0,22)'%z)
    on=m['HIT_ON']
    if 'CHARGE_READY' in m:
        add(m['CHARGE_READY']-1,'CREATE_GFX(16,31,32,-371,-167,4,4,4)')
        sound(on-4,'HEW')
    if s.startswith('FSMASH'):
        dust(17,-95)
    elif s=='USMASH':
        dust(12,-54)
    elif s=='DSMASH':
        dust(18,531)
        sound(18,'CLANK')
        add(18,'SCREEN_SHAKE(0)')
        sound(30,'GLOVE')
    elif s=='DASH_ATTACK':
        dust(18,126)
    elif s=='JAB_1':
        sound(4,'GLOVE')
    else:
        sound(on-2,'CLEAVER')
    return rows

def parse(text,s):
    # Read only this attack through its END. Old WAITs can split at a cue.
    body=text.split('    '+alias(s).lower()+':',1)[1].split('Moveset.END()',1)[0]
    result=defaultdict(list);t=0
    for line in body.splitlines():
        cmd=line.split('//')[0].strip()
        if not cmd:continue
        delay=re.fullmatch(r'Moveset\.(WAIT|AFTER)\((\d+)\)',cmd)
        if delay:
            t=int(delay[2])+(t if delay[1]=='WAIT' else 0)
        else:
            result[t].append(cmd)
    return result

def moves(meta):
    from foley import install_sounds
    install_sounds()
    records={}
    for family in ['Attacks','Combat','Dash']:
        name=family.lower()+'_data.asm'
        text=(SRC/name).read_text()
        body=['// M06. Finite ground strikes. Native timing, contact groups and dash carry.',
            'scope DrMundo'+family+'Data {']
        routes='DrMundo'+family+'.asm'
        asm=(SRC/routes).read_text() if family!='Dash' else ''
        for slot,(act,) in SLOTS.items():
            if group(slot)!=family:continue
            marker=marks(meta,slot)
            events=parse(text,slot)
            cues=schedule(slot,marker)
            records[slot]=dict(action=act,markers=marker,cues=cues,events=events)
            body.append('    '+slot.lower()+':')
            k=0
            for t in sorted(set(cues)|set(events)):
                if t>k:
                    body.append('    Moveset.'+('AFTER(6)' if slot=='DASH_ATTACK' and t==6 else f'WAIT({t-k})'))
                body.extend('    '+s for s in events.get(t,[])+cues.get(t,[]))
                k=t
            body.append('    Moveset.END()')
            if '_MID_' in slot:
                key='FTilt' if family=='Attacks' else 'FSmash'
                key+='MidHigh' if slot.endswith('HIGH') else 'MidLow'
                old,=[l for l in asm.splitlines() if 'Action.'+key+',' in l]
                new=old.replace(alias(slot),slot).replace(alias(slot).lower(),slot.lower())
                asm=asm.replace(old,new)
        if family=='Combat':body.append(text[text.index('    nair:'):].rstrip())
        elif family=='Dash':body.append(text[text.index('}'):].rstrip())
        else:body.append('}')
        (PKG/name).write_text('\n'.join(body)+'\n',newline='\n')
        if asm:(PKG/routes).write_text(asm,newline='\n')
    meta['ground']=dict(version='M06',actions=records,base_manifest=digest(SRC/'source-manifest.json'),
        provenance='Replaces the historical attack, ground combat and dash pose reports. M05 collision commands and windows retained. Actual reach follows the new poses.')
