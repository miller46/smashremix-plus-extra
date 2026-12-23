"""Layer original short sounds over the M06 collision and autocancel commands."""
from ward import *
import math,random,struct,wave
sys.path.append(str(HERE.parent/'ground'))
from scripts.drmundo.ground.commands import parse

def sample(name,n,level):
    rng=random.Random(n)
    low=mid=0.
    values=[]
    for i in range(n):
        t=i/16000
        air=rng.uniform(-1,1)
        low+=.055*(air-low)
        mid+=.21*(air-mid)
        def strike(f,sweep,decay):
            return math.sin(math.tau*(t*f+sweep*(1-math.exp(-65*t))))*math.exp(-decay*t)
        if name=='belly':
            # A slapped skin, with a little answering wobble as it stretches.
            v=strike(104,1.85,19)+.36*strike(203,2.8,29)+1.45*mid*math.exp(-98*t)
            v+=.29*math.sin(math.tau*(141*t-.31*math.sin(42*t)))*math.exp(-13*t)
        else:
            # Short low leather impact and the grit of a second boot.
            v=.86*strike(71,.68,31)+.45*strike(152,.45,41)+2.6*low*math.exp(-23*t)
            v+=mid*(math.exp(-56*t)+.56*math.exp(-84*abs(t-.032)))
        values.append(v*min(1,i/12,(n-1-i)/352))
    gain=level*32767/max(map(abs,values))
    with wave.open(str(PKG/'sounds'/(name+'.wav')),'wb') as f:
        f.setparams((1,2,16000,0,'NONE','not compressed'))
        f.writeframes(struct.pack('<%dh'%n,*(round(v*gain) for v in values)))

def schedule(s):
    def sound(n):return 'Moveset.SFX(MundoSounds.FGM.'+n+')'
    def dust(z):return 'Moveset.CREATE_GFX(0,18,0,12,%d,16,0,22)'%z
    glint='Moveset.CREATE_GFX(16,31,32,-371,-167,4,4,4)'
    if s in AERIALS:
        return dict(NAIR={6:[sound('BELLY')]},FAIR={6:[glint],7:[sound('HEW')]},
            BAIR={8:[sound('GLOVE')]},UAIR={5:[sound('CLEAVER')]},
            DAIR={8:[glint],9:[sound('HEW')]})[s]
    cues={1:[sound('BOOTS'),dust(-107 if s=='LANDING_BAIR' else 64)]}
    if s=='LANDING_DAIR':
        cues[3]=[sound('CLANK'),dust(343),'Moveset.SCREEN_SHAKE(0)']
    return cues

def install(meta):
    sample('belly',3632,.69)
    sample('boots',2512,.61)
    old=(SRC/'config.yaml').read_bytes()
    last=b'  "7FC3": clank'
    assert old.count(last)==1
    sep=b'\r\n' if b'\r\n' in old else b'\n'
    (PKG/'config.yaml').write_bytes(old.replace(last,sep.join([last,b'  "7FC4": belly',b'  "7FC5": boots'])))
    text=(SRC/'combat_data.asm').read_text()
    body=[text[:text.index('    nair:')].rstrip(),'    // M07 aerials and dedicated landings']
    records={}
    for s,act in SLOTS.items():
        cues=schedule(s)
        events=parse(text,s)
        records[s]=dict(action=act,markers=markers(s),cues=cues,events=events)
        body.append('    '+s.lower()+':')
        prev=0
        for t in sorted(set(cues)|set(events)):
            if t>prev:body.append(f'    Moveset.WAIT({t-prev})')
            body.extend('    '+cmd for cmd in events.get(t,[])+cues.get(t,[]))
            prev=t
        body.append('    Moveset.END()')
    body.append(text[text.index('    charge_frames:'):].rstrip())
    (PKG/'combat_data.asm').write_text('\n'.join(body)+'\n',newline='\n')
    meta['aerials']=dict(version='M07',actions=records,base_manifest=digest(SRC/'source-manifest.json'),
        provenance='Replaces the historical air and landing pose reports. M06 hit commands and windows retained. Actual reach follows the new poses.')
