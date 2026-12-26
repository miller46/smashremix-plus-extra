"""Fighter-specific command tables. Active times come from the pose definitions."""
from acting import STRIKES,AIRS
from special import hit,script,SLAM,SPARK,CLEAR
from install import native,emit

def strike(k):
    arm=[(10,(-47,-12,10),139),(9,(56,0,0),103)]
    point=[(16,(41,-12,-3),95),(15,(37,0,0),84)]
    def leg(foot):return [(foot,(32,-2,0),103),(foot-2,(96,0,0),94)]
    _,n,on,off,d,a,base,growth,part=STRIKES[k]
    boxes={'point':point,'book':arm,'foot':leg(28),'both':leg(28)+leg(23),'back':leg(23),
           'stamp':[(28,(29,0,0),106),(23,(29,0,0),106),(26,(85,0,0),92)],
           'shoulder':[(14,(15,0,0),122),(6,(0,66,0),137),(16,(35,0,0),105)]}[part]
    if k=='DTILT':boxes.append((0,(0,64,121),89))
    if k.startswith('FSMASH') or k.startswith('FTILT'):boxes.append((0,(0,305,145),111))
    heavy='SMASH' in k or k in ['DAIR','FAIR','DASH_ATTACK']
    def make(boxes,angle):
        return [hit(j,i,p,r,d,angle,base,growth,heavy=heavy) for i,(j,p,r) in enumerate(boxes)]
    schedule={on:make(boxes,a),off:CLEAR,on-1:[SLAM if part=='book' and heavy else 'SFX(0x43)' if heavy else 'SFX(0x2B)']}
    if part=='book':schedule[on].append(SPARK)
    if 'SMASH' in k:schedule[on].append('SCREEN_SHAKE(0)')
    if k.startswith('FSMASH'):
        schedule[9]=['CREATE_GFX(0,18,0,18,-108,10,0,13)']
    if k=='USMASH':schedule[8]=['CREATE_GFX(0,18,0,18,0,16,0,26)']
    if k=='DASH_ATTACK':schedule[2]=['CREATE_GFX(0,18,0,18,-125,16,0,26)']
    if k=='DSMASH':
        schedule[on].append('CREATE_GFX(0,18,0,18,165,12,0,14)')
        schedule[20]=[SLAM]
        schedule[21]=[SPARK,'CREATE_GFX(0,18,0,18,-165,12,0,14)']+make(arm,143)
        schedule[26]=CLEAR
    if k in AIRS:
        schedule[0]=['dw 0x58000000']
        schedule[3]=['dw 0x58000064']
        schedule[n-6]=['dw 0x58000000']
    if k.startswith('JAB'):schedule[0]=['dw 0x58000000']
    if k=='JAB_1':schedule[9]=['dw 0x58000001']
    return schedule

def install(pkg,lines):
    attack=native('HumanoidAttacks.asm')
    attack=attack[attack.index('scope MisesAttacks'):attack.index('Character.edit_action_parameters')]+attack[attack.index('Character.table_patch_start'):]
    attack=attack.replace('MisesAttacksData.inactive','MisesMovesData.empty_moveset')
    entries=['scope MisesBook {','    OS.align(4)','    charge_frames:','    db 7,6,5,0',
             '    ChargeSmashAttacks.set_charged_smash_attacks(Character.id.MISES,charge_frames)']
    table=[]
    def route(k,i):
        flags='0x40000001' if k=='DASH_ATTACK' else '0x1'
        table.append(f'Character.edit_action_parameters(MISES,0x{i:X},File.MISES_ANIM_{k},MisesBook.{k.lower()},{flags})')
    for k,(i,*_) in STRIKES.items():
        entries.append(script(k.lower(),strike(k)))
        route(k,i)
    for i,air in enumerate(AIRS,214):
        k='LANDING_'+air
        entries.append(script(k.lower(),{1:['SFX(0x43)','CREATE_GFX(0,18,0,18,0,14,0,21)']} if air=='DAIR' else {}))
        route(k,i)
    entries.append(script('taunt',{0:['SLOPE_CONTOUR(3)'],23:[SLAM],41:['SFX(0x2B)'],60:['SET_FLAG(1)']}))
    route('TAUNT',189)
    emit(pkg/'seminar.asm','\n'.join([*entries,'}',attack,*table]))
    lines.append('include "./seminar.asm"')
    # Same common capture/release implementation as the matched native26 human library.
    # Preserve its dedicated GrabWait input slot at +0x9DC.
    grabs=native('HumanoidGrabs.asm')
    assert 'sw t0,0x9DC(a0)' in grabs and 'sw t0,0x9D8(a0)' not in grabs
    emit(pkg/'MisesGrabs.asm',grabs)
    emit(pkg/'grabs_data.asm',native('grabs_data.asm').replace('WAIT(3)','WAIT(4)').replace('18,-4,4,34','35,-9,-2,111'))
    lines.extend(['scope Mises {','include "./MisesGrabs.asm"','}',native('HumanoidEntrance.asm')])
    for i,key in [(1,'VICTORY_1'),(2,'VICTORY_2'),(3,'VICTORY_3'),(5,'LOSE')]:
        lines.append(f'Character.edit_menu_action_parameters(MISES,{i},File.MISES_ANIM_MENU_{key},MisesMovesData.empty_moveset,0x1)')
