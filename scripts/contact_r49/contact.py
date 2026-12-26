"""Matched source overlays. Every new center inherits its phase and hit properties."""
import re
from pose import POSES,pose

NINJAS=('SubZero','Scorpion')
FILES={
    'Boris':('melee','usp'),
    'Skellington':('moves',),
    'DrMundo':('attacks','combat','dash'),
    'SubZero':('attacks','combat','dash','grabs','special'),
    'Scorpion':('attacks','combat','dash','grabs','specials'),
}


def contacts(n,move,phase,original):
    joint,slot,_,x,y,z,r=original[:7]
    centers=[(joint,x,y,z,r)]

    def widen(size):
        centers[0]=(joint,x,y,z,max(r,size))

    def inside(h,forward,radius):
        centers.append((0,0,h,forward,radius))

    def limb(dx,dy,dz,radius):
        centers.append((joint,dx,dy,dz,radius))

    if n in NINJAS:
        sub=n=='SubZero'
        if move in ('jab1','jab2','grab'):
            widen(82 if move!='grab' else 90)
            # Follow the glove even when the second punch swaps hands.
            offset=({'jab1':(-16,52,-57),'jab2':(-37,56,26),'grab':(5,39,63)}
                    if sub else {'jab1':(-3,-71,9),'jab2':(-18,-70,37),'grab':(14,-75,-6)})
            limb(*offset[move],93 if move!='grab' else 100)
        elif move.startswith(('ftilt','fsmash')):
            high=move.endswith('high')
            low=move.endswith('low')
            tilt=move.startswith('ftilt')
            widen(90)
            # Keep upward angles punishable from underneath. Fill the shin
            # between the planted fighter and the far toe of the kick.
            inside(390 if high else (196 if low else 295),246,119)
            inside(470 if high else (232 if low and tilt else 354),382 if sub else 350,121)
        elif move=='dtilt':
            widen(88)
            inside(115,242,94)
        elif move=='dashattack':
            widen(95)
            inside(307 if sub else 284,211,125)
        elif move=='utilt':
            widen(95)
            limb(*((-90,-28,95) if sub else (-65,-8,73)),100)
        elif move=='usmash':
            widen(94)
            limb(*((-11,74,56) if sub else (47,-55,-5)),100)
        elif move=='dsmash':
            widen(89)
            inside(97,220 if phase==0 else -220,90)
        elif move in ('nair','fair','bair','uair','dair'):
            widen(91)
            centers.append((joint-1 if joint==16 else 26,50,0,0,85))
        elif move=='slideground':
            widen(87)
            inside(93,213,96)
        elif move in ('uspground','uspair','usp'):
            widen(98)
            centers.append((15,36,0,0,92))
    elif n=='DrMundo' and slot==0:
        if move=='jab1':
            widen(115)
            limb(105,-77,-66,126)
        elif move in ('jab2','dtilt') or move.startswith(('ftilt','fsmash')):
            # Mundo's outer cleaver sphere often sits entirely in front of
            # the fighting plane. Supply the on-plane part of the same slash.
            h=next((v for k,v in [('midhigh',336),('midlow',223),('high',392),('low',168)]
                    if move.endswith(k)),{'dtilt':136,'jab2':287}.get(move,282))
            inside(h,252,133)
            inside(h,425 if move.startswith('fsmash') else 374,141)
        elif move=='dsmash':
            side=1 if phase==0 else -1
            inside(164,244*side,135)
            inside(184,389*side,140)
        elif move=='dashattack':
            inside(298,233,132)
        elif move in ('utilt','usmash','uair'):
            # Track the cleaver in its rising arc, reserving the high finish.
            if move=='uair':
                limb(-2,-148,144,210)
            else:
                limb(*((34,-132,174) if move=='utilt' else (-19,-187,111)),156)
        elif move=='bair':
            inside(304,-283,145)
        elif move=='fair':
            centers.append((15,65,0,0,154))
    elif n=='Boris':
        if move in ('utilt','usmash'):
            # A second moving center along the leading glove edge. It rises
            # with joint 10. No low hit remains during the overhead portion.
            limb(115 if move=='utilt' else 142,30,78,95 if move=='utilt' else 111)
        elif move in ('ledgequick2','ledgeslow2'):
            limb(112,-92,85,95)
        elif move in ('ftilthigh','ftiltmidhigh','fsmashhigh'):
            inside(402 if move!='ftiltmidhigh' else 358,184,108)
        elif move=='dair':
            # The original downward punch only had a wrist contact.
            limb(130,0,0,94)
        elif move=='bair':
            widen(80)
        elif move in ('ftilt','ftiltmidlow','ftiltlow','dtilt','dashattack','nair','fair',
                      'getupfront','getupback','rapidloop'):
            widen(77)
        elif move=='moveset':
            # The three keyboard points previously overwrote slot zero.
            slot=phase
    elif n=='Skellington':
        if move in ('jab1','jab2','jab3','dashattack','utilt'):
            offset={'jab1':(74,49,-89),'jab2':(118,-35,-82),'jab3':(-98,19,49),
                    'dashattack':(98,36,54),'utilt':(72,-140,64)}[move]
            limb(*offset,104)
        elif move=='ftilt':
            widen(98)
        elif move.startswith('fsmash'):
            inside(383 if move=='fsmashhigh' else (204 if move=='fsmashlow' else 287),222,101)
        elif move=='dtilt':
            widen(92)
    assert slot+len(centers)<=4
    gap=int(n=='DrMundo' and move=='dashattack' and slot==0)
    return [[bone,slot+i+(gap if i else 0),original[2],a,b,c,r,*original[7:]]
            for i,(bone,a,b,c,r) in enumerate(centers)]


def overlay(n,source):
    # Restrict substitutions to the matched fighter's authored hit commands.
    result=[]
    move=None
    for line in source.decode().splitlines(keepends=True):
        label=re.fullmatch(r'\s*(\w+):\s*',line)
        if label:
            move=label[1].lower().removesuffix('_moveset').replace('_','')
            phase=0
        hit=re.fullmatch(r'(\s*)Moveset.HITBOX\(([^)]+)\)(\s*)',line)
        if not hit:
            result.append(line)
            continue
        original=[int(k.strip(),0) for k in hit[2].split(',')]
        assert len(original)==19 and move
        edited=contacts(n,move,phase,original)
        phase+=1
        if edited==[original]:
            result.append(line)
        else:
            for args in edited:
                assert args[7:]==original[7:]
                result.append(hit[1]+'Moveset.HITBOX('+', '.join(map(str,args))+')'+hit[3])
    assert ''.join(result).encode()!=source,n
    return ''.join(result).encode()


def apply(work,update,replace):
    for name,groups in FILES.items():
        for group in groups:
            update(name,group+'_data.asm',lambda raw:overlay(name,raw))
    # R48's appender stores uncompressed clips. Refresh the isolated append
    # cache only for identified, same-size inputs; preserve relocation chains,
    # heap bounds, all file offsets and the original CRC/assembly workflow.
    path=work/'smashremix/roms/original_extra.z64'
    cache=bytearray(path.read_bytes())
    for name,clips in POSES.items():
        for clip in clips:
            rel='animations/'+clip+'.bin'
            src=(work/'extra_characters'/name/rel).read_bytes()
            data=pose(name,clip,src)
            assert len(data)==len(src) and src[:104]==data[:104]
            assert cache.count(src)==1,(name,clip)
            offset=cache.index(src)
            cache[offset:offset+len(src)]=data
            def same(x):
                assert x==src
                return data
            update(name,rel,same)
    replace(path,cache)
