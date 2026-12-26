"""Author the contact windows for the wrestler. Each row is one shared hit group."""
import re
# start, stop, bone(s), size, percent, launch angle, base, growth, foot
STRIKES={
'jab_1':[(4,7,(10,9),110,4,73,23,20,0)],
'jab_2':[(6,10,(16,15),123,7,44,37,74,0)],
'ftilt':[(10,14,(28,26),124,11,37,31,85,1)],
'utilt':[(8,13,(16,15),132,10,88,46,79,0)],
'dtilt':[(10,15,(28,26),111,9,28,34,76,1)],
'dash_attack':[(8,14,(16,15,6),143,13,58,48,79,0)],
'fsmash':[(14,18,(16,15),151,19,39,45,96,0)],
'usmash':[(12,17,(28,26),148,18,83,45,98,1)],
'dsmash':[(12,16,(28,26),133,16,27,48,87,1),(24,28,(23,21),131,15,31,49,87,1)],
'nair':[(6,21,(9,10,15,16),147,11,58,40,81,0)],
'fair':[(9,21,(23,28,21,26),126,15,36,43,94,1)],
'bair':[(7,13,(15,14),145,14,41,42,95,0)],
'uair':[(6,12,(12,11),139,12,84,38,92,0)],
'dair':[(10,13,(26,25),125,14,270,24,82,1),(13,21,(26,25),114,8,61,31,69,1)]}
AUTO={'nair':(3,26),'fair':(4,29),'bair':(4,28),'uair':(3,23),'dair':(6,32)}
for suffix in ('_high','_low'):STRIKES['ftilt'+suffix]=STRIKES['ftilt']
def script(name):
    t=0;out=['Moveset.END_HITBOXES()']
    def at(frame):
        nonlocal t
        if frame>t:out.append(f'Moveset.WAIT({frame-t})')
        assert t<=frame
        t=frame
    if name in AUTO or name.startswith('jab_'):out.append('dw 0x58000000')
    if name in AUTO:
        at(AUTO[name][0]);out.append('dw 0x58000064')
    for ix,(on,off,joints,r,dmg,angle,b,k,shoe) in enumerate(STRIKES[name]):
        at(on)
        if ix==0:out.append('Moveset.SFX(0x002B)')
        for i,j in enumerate(joints):
            out.append(f'Moveset.HITBOX({j},{i},0,0,0,0,{r},1,1,{dmg},0,0,1,{b},0,{k},{angle},{shoe},{2 if dmg>=13 else 1})')
        at(off)
        if name!='dair' or ix==1:out.append('Moveset.END_HITBOXES()')
    if name in AUTO:
        at(AUTO[name][1]);out.append('dw 0x58000000')
    if name=='jab_1':
        at(12);out.append('dw 0x58000001')
    return '\n    '.join(out+['Moveset.END()'])
def combat(pkg,step):
    from stage import BASE,put
    for file in ('attacks_data','combat_data','dash_data'):
        text=(BASE/'rules'/(file+'.asm')).read_text().replace('Humanoid','Zangief')
        for k in STRIKES:
            if k in AUTO and step<6:continue
            text=re.sub(r'(    '+k+r':\n).*?Moveset.END\(\)',lambda m:m[1]+'    '+script(k),text,flags=re.S)
        put(pkg/(file+'.asm'),text)
    p=pkg/'ZangiefCombat.asm'
    lines=p.read_text().splitlines()
    for i,l in enumerate(lines):
        if step<6 and 'Air' in l:lines[i]=''
        for suf in ('High','Low'):
            if 'FSmash' in l and suf in l:lines[i]=l.replace('ANIM_FSMASH,','ANIM_FSMASH_'+suf.upper()+',')
    put(p,'\n'.join(lines)+'\n')
