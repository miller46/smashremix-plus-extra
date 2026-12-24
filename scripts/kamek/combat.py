"""Combat timing shared by authored Actions, collision commands and review."""
from body import *
times={
 'JAB_1':(5,8,4,63),'JAB_2':(8,12,7,43),'FTILT':(9,14,9,40),'UTILT':(9,16,10,92),
 'DTILT':(8,14,8,68),'DASH_ATTACK':(9,17,10,50),'FSMASH':(17,23,16,39),
 'USMASH':(13,19,15,85),'DSMASH':(15,20,13,32),'NAIR':(6,21,8,52),
 'FAIR':(10,21,12,39),'BAIR':(9,20,12,38),'UAIR':(7,19,10,84),'DAIR':(12,26,13,270)}
orb=np.rint((tip-xyz[12])@R[12]).astype(int)
def at(p):return ','.join(map(str,np.rint(p).astype(int)))
def commands(s):
    key=s.split('_')[0] if s.startswith(('FTILT','FSMASH')) else s
    a,b,pct,angle=times[key];air=s.endswith('AIR');smash='SMASH' in s
    out=[];tick=0
    def event(t,code):
        nonlocal tick
        if t>tick:out.append(f'Moveset.WAIT({t-tick})')
        assert t>=tick
        tick=t;out.append(code)
    def hits(t,rear=False):
        k=0
        def box(j,pos,size,damage,el=0):
            nonlocal k
            base=19 if s=='JAB_1' else 34 if smash else 27
            kb=40 if s=='JAB_1' else 95 if smash else 81
            sound=2 if el else 0
            event(t,f'Moveset.HITBOX({j},{k},0,{at(pos)},{size},1,1,{damage},0,{el},1,{base},0,{kb},{angle},{sound},2)')
            k+=1
        if key=='JAB_1':
            box(10,[0,0,0],134,pct);box(6,[0,0,89],128,pct);return
        box(16,orb,130 if smash else 118,pct,2)
        box(16,.38*orb,117,pct-1)
        box(16,[0,0,0],126,pct-2)
        if key=='NAIR':box(10,[0,0,0],151,pct)
        else:box(6,[0,-50 if key in ('DTILT','DSMASH') else 20,-84 if rear or key=='BAIR' else 84],143,pct-2)
    if key=='DASH_ATTACK':event(0,'dw 0x50000000')
    event(0,'Moveset.END_HITBOXES()')
    if air or key.startswith('JAB'):event(0,'dw 0x58000000')
    if air:event(4,'dw 0x58000064')
    if key=='DASH_ATTACK':event(6,'dw 0x98004C00,0,0,0')
    if smash:event(a-6,f'Moveset.CREATE_GFX(16,31,{at(orb)},4,4,4)')
    event(a-2,'Moveset.SFX('+('KamekSounds.FGM.GLYPH' if smash or key in ('FAIR','UAIR') else '0x29')+')')
    hits(a)
    event(b,'Moveset.END_HITBOXES()')
    if key=='JAB_1':event(11,'dw 0x58000001')
    if key=='DSMASH':
        event(29,'Moveset.SFX(0x29)');hits(31,True);event(37,'Moveset.END_HITBOXES()')
    if air:event(b+8,'dw 0x58000000')
    event(tick,'Moveset.END()')
    return '    '+s.lower()+':\n    '+'\n    '.join(out)
def generate(binding):
    attacks=[];combat=[]
    for s in binding:
        if s=='DASH_ATTACK':
            yield 'dash_data.asm',('scope KamekDashData {\n'+commands(s)+'\n}\n'+
              'Character.edit_action_parameters(KAMEK,0xC0,File.KAMEK_ANIM_DASH_ATTACK,KamekDashData.dash_attack,0x40000001)')
        elif s.startswith('JAB') or 'TILT' in s:attacks.append(commands(s))
        elif 'SMASH' in s or s in ('NAIR','FAIR','BAIR','UAIR','DAIR'):
            combat.append(commands(s))
            if s.endswith('AIR'):combat.append('    landing_'+s.lower()+':\n    Moveset.END_HITBOXES()\n    Moveset.END()')
    yield 'attacks_data.asm','scope KamekAttacksData {\n'+'\n'.join(attacks)+'\n}'
    yield 'combat_data.asm','scope KamekCombatData {\n'+'\n'.join(combat)+'\n    charge_frames:\n    db 11,8,10,0\n}'
