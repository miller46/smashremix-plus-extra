"""Generate only Rodman's commands. Use the established native wrist and landing contracts."""
import json
from .timing import HITS,LAND,MARKERS

def commands(keys,scope):
    lines=['scope Rodman'+scope+'Data {']
    for k in keys:
        lines.extend(['    '+k.lower()+':','    Moveset.END_HITBOXES()'])
        events={}
        def at(t,s):events.setdefault(t,[]).append('    '+s)
        if k in LAND:
            at(0,'dw 0x58000000')
            at(3,'dw 0x58000064')
            at(LAND[k][0],'dw 0x58000000')
        for h in HITS[k]:
            at(h.start,'Moveset.SFX(0x002B)')
            for i,j in enumerate(h.joints):
                foot=j>=21
                offset,size={6:(12,73),14:(28,66),16:(17,39),10:(17,39),28:(24,48),23:(24,48)}.get(j,(46,58))
                level=2 if h.damage>=11 else 1
                at(h.start,f'Moveset.HITBOX({j},{i},0,{offset},0,0,{size},1,1,{h.damage},0,0,1,{h.base},0,{h.growth},{h.angle},{int(foot)},{level})')
            at(h.stop,'Moveset.END_HITBOXES()')
        prev=0
        for t,code in sorted(events.items()):
            if t!=prev:lines.append(f'    Moveset.WAIT({t-prev})')
            lines.extend(code)
            prev=t
        lines.append('    Moveset.END()')
        if k in LAND:lines.extend(['    landing_'+k.lower()+':','    Moveset.END_HITBOXES()','    Moveset.END()'])
    return '\n'.join(lines+['}',''])

def attacks(pkg,text,rules):
    def rule(stem):
        return (rules/(stem+'.asm')).read_text().replace('Humanoid','Rodman').replace('HUMANOID','RODMAN')
    def save(stem,s):
        (pkg/(stem+'.asm')).write_text(s,encoding='utf8',newline='\n')
    clips=json.loads((pkg/'foundation.json').read_bytes())['clips']
    for k,marks in MARKERS.items():assert dict(clips[k]['markers'])==marks
    save('attacks_data',commands([k for k in HITS if 'TILT' in k],'Attacks'))
    save('dash_data',commands(['DASH_ATTACK'],'Dash'))
    save('combat_data',commands([k for k in HITS if 'SMASH' in k or k in LAND],'Combat'))
    save('grabs_data',rule('grabs_data').replace('16,0,0,18,-4,4,34','16,0,0,10,-4,4,53'))
    hook='dw RodmanKit.on_action_changed_'
    assert text.count(hook)==1
    text=text.replace(hook,'dw Rodman.route_')
    text+="""
scope Rodman {
    scope route_: {
        addiu t0,a1,-0xA6
        sltiu t0,t0,5
        beqz t0,_special
        nop
        j RodmanGrabs.on_action_changed_
        nop
        _special:
        j RodmanKit.on_action_changed_
        nop
    }
    include "./attacks_data.asm"
"""
    text+='\n'.join(l for l in rule('HumanoidAttacks').splitlines() if 'Tilt' in l)+'\n'
    text+=rule('HumanoidCombat')+'\n'+rule('HumanoidDash')+'\n'
    helper,routes=rule('HumanoidGrabs').split('// Fourth native hidden flag')
    save('RodmanGrabs',helper)
    return text+'include "./RodmanGrabs.asm"\n// Fourth native hidden flag'+routes.split('Character.table_patch_start')[0]+'}\n'
