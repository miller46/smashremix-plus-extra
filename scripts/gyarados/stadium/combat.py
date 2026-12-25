"""Combat timing shared by authored Actions, collision commands and review."""
from body import *
times={
 'JAB_1':(5,8,4,63),'JAB_2':(8,12,7,43),'FTILT':(9,14,9,40),'UTILT':(9,16,10,92),
 'DTILT':(8,14,8,68),'DASH_ATTACK':(9,17,10,50),'FSMASH':(17,23,16,39),
 'USMASH':(13,19,15,85),'DSMASH':(15,20,13,32),'NAIR':(6,21,8,52),
 'FAIR':(10,21,12,39),'BAIR':(9,20,12,38),'UAIR':(7,19,10,84),'DAIR':(12,26,13,270)}
orb=np.rint((tip-xyz[8])@R[8]).astype(int)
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
        # Cover the striking surface and the contact gap to the belly.
        dmg=pct+(2 if key.startswith('JAB') else 6 if smash else 4)
        def hit(j,offset,r,power=0):
            box(j+4,np.array(offset)@R[j],round(2.21*r),dmg+power)
        # Slot 6 is a socket on the lips. Slot 1 stays over the ground marker.
        if key in ('BAIR','DTILT') or rear:
            # Split the fan on its broad axis, in the tip joint's local basis.
            # Catch both corners without filling the space over the sweep.
            box(28,[-64,291,111],564,dmg)
            box(28,[-62,290,-88],564,dmg)
        if key=='BAIR' or rear:
            hit(18,[0,0,0],190,-2);hit(1,[0,38,-202],212,-3)
        elif key=='DTILT':
            hit(1,[0,-9,258],214,-2);hit(1,[0,0,451],176,-2)
        elif key in ('USMASH','UTILT','UAIR'):
            hit(8,[0,124,167],215);hit(6,[0,26,0],212,-1)
            if key=='UAIR':hit(7,[0,24,30],211,-3)
            else:hit(1,[0,15,526],275,-3)
            if key=='UAIR':hit(9,[0,125,-32],190,-2)
            else:hit(1,[0,41,263],246,-2)
        elif key in ('DAIR','NAIR'):
            hit(1,[0,-34,0],261);hit(4,[0,-141,117],215)
            hit(6,[0,0,0],210);hit(16,[0,0,-54],228,-2)
        else:
            hit(6,[0,0,18],200 if smash else 172)
            hit(8,[0,-83,99],203,-1)
            hit(1,[0,28,241],274,-2)
            hit(1,[0,21,519],260,-1)
    if key=='DASH_ATTACK':event(0,'dw 0x50000000')
    event(0,'Moveset.END_HITBOXES()')
    if air or key.startswith('JAB'):event(0,'dw 0x58000000')
    if air:event(4,'dw 0x58000064')
    if key=='DASH_ATTACK':event(6,'dw 0x98004C00,0,0,0')
    if smash:event(a-6,f'Moveset.CREATE_GFX(12,31,{at(orb)},4,4,4)')
    event(a-2,'Moveset.SFX('+('GyaradosSounds.FGM.ROAR' if smash or key in ('FAIR','UAIR') else '0x29')+')')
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
            yield 'dash_data.asm',('scope GyaradosDashData {\n'+commands(s)+'\n}\n'+
              'Character.edit_action_parameters(GYARADOS,0xC0,File.GYARADOS_ANIM_DASH_ATTACK,GyaradosDashData.dash_attack,0x40000001)')
        elif s.startswith('JAB') or 'TILT' in s:attacks.append(commands(s))
        elif 'SMASH' in s or s in ('NAIR','FAIR','BAIR','UAIR','DAIR'):
            combat.append(commands(s))
            if s.endswith('AIR'):combat.append('    landing_'+s.lower()+':\n    Moveset.END_HITBOXES()\n    Moveset.END()')
    yield 'attacks_data.asm','scope GyaradosAttacksData {\n'+'\n'.join(attacks)+'\n}'
    yield 'combat_data.asm','scope GyaradosCombatData {\n'+'\n'.join(combat)+'\n    charge_frames:\n    db 11,8,10,0\n}'
