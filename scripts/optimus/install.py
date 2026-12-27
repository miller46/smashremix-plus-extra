"""Create fighter-owned action tables and event data for the matched mesh and clips."""
from pathlib import Path
import json,shutil,struct
from effects import sound
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def read(path):return json.loads(path.read_bytes())
def change(file,old,new):
    text=file.read_text()
    assert old in text,old
    file.write_text(text.replace(old,new))

def visual(p):
    report=read(p/'displays.json')
    looks=report['displays']
    robot=looks['Robot']
    joints=sorted(map(int,robot))
    assert len(joints)==16
    main=(p/'main.bin').read_bytes()
    anchor=-0x42c
    off=struct.unpack_from('>H',main,1160+anchor+2)[0]*4
    assert off in robot.values()
    def row(values,kind='dw'):return kind+' '+','.join(map(str,values))+'\n'
    paints=report.get('paints',[{}])
    table=f"""constant ANCHOR({anchor})
constant MODEL_OFFSET({off})
constant MODEL_LIMIT({hex(0x80800000-report['length'])})
constant APPROVAL({looks['Approval']['12']})
constant ENERGON({looks['Energon']['12']})
constant IGNITION_L({looks['Ignition']['19']})
constant IGNITION_R({looks['Ignition']['24']})
constant JETS_L({looks['Jets']['19']})
constant JETS_R({looks['Jets']['24']})
constant PAINT_COUNT({len(paints)})
OS.align(4)
offsets:
"""+row([0x8e8+(4+j)*4 for j in joints],'dh')+'models:\n'
    for paint in paints:
        table+=row([paint.get(str(j),robot[str(j)]) for j in joints])
        table+=row([paint.get('Truck',looks['Truck']['1']) if j==1 else report['empty'] for j in joints])
    (p/'panels.asm').write_text(table)
    # Same entry/return register contract as the existing uniform selector.
    regs='ra at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 t8 t9'.split()
    def stack(op):return ''.join(f'        {op} {r},{4*i}(sp)\n' for i,r in enumerate(regs))
    wrapper='    scope render_update_: {\n        addiu sp,sp,-0x50\n'+stack('sw')
    wrapper+='        jal update_\n        or a0,s8,r0\n'+stack('lw')
    wrapper+='        addiu sp,sp,0x50\n        j CharEnvColor.override_env_color_._return\n        nop\n    }\n}\n'
    (p/'PrimeLook.asm').write_text((HERE/'visual.asm').read_text()+wrapper)
    template=(ROOT/'extra_characters/Blitz/additions/uniforms.yaml').read_text()
    (p/'additions/panels.yaml').write_text(template.replace('BLITZ','OPTIMUS').replace('blitz-per-actor-uniforms','optimus-panels').replace('BlitzUniforms','PrimeLook'))

def actions(p):
    clips=read(p/'animation_sources.json')
    def n(k):return clips[k]['duration_ticks']
    special={'AXE':0xe4,'FOLD':0xe6,'DRIVE':0xe7,'RAM':0xe8,'UNFOLD':0xe9,'BOOST':0xeb}
    src=(HERE/'Prime.asm').read_text().replace('    constant AXE',f"""    constant BOOST_TIME({n('BOOST')})
    OS.align(4)
    durations:
    db {n('AXE')},0,{n('FOLD')},0,{n('RAM')},{n('UNFOLD')},0,0
    constant AXE""")
    src+="""
scope PrimeMoves {
    OS.align(4)
    quiet:
    Moveset.END_HITBOXES()
    Moveset.END()
    axe:
    Moveset.END_HITBOXES()
    Moveset.WAIT(7)
    Moveset.SFX(0x006A)
    Moveset.WAIT(6)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(16,0,0,142,0,0,110,1,1,17,3,1,1,32,0,92,42,2,2)
    Moveset.HITBOX(16,1,0,40,0,0,72,1,1,14,1,1,1,26,0,83,49,2,2)
    Moveset.WAIT(8)
    Moveset.END_HITBOXES()
    Moveset.END()
    boost:
    Moveset.END_HITBOXES()
    Moveset.WAIT(5)
    Moveset.SFX(Optimus.FGM.THRUST)
    Moveset.WAIT(2)
    Moveset.CREATE_GFX(0,13,0,0,0,0,0,0)
    Moveset.HITBOX(16,0,0,35,0,0,82,1,1,12,0,1,1,30,0,84,78,0,2)
    Moveset.HITBOX(6,1,0,0,50,70,112,1,1,9,0,1,1,30,0,73,76,0,2)
    Moveset.WAIT(13)
    Moveset.END_HITBOXES()
    Moveset.END()
    unfold:
    Moveset.END_HITBOXES()
    Moveset.SFX(Optimus.FGM.SHIFT)
    Moveset.END()
    fold:
    Moveset.END_HITBOXES()
    Moveset.SFX(Optimus.FGM.SHIFT)
    Moveset.WAIT(8)
    ram:
    Moveset.END_HITBOXES()
    Moveset.SFX(Optimus.FGM.DIESEL)
    Moveset.WAIT(4)
    Moveset.HITBOX(5,0,0,0,-86,286,114,1,1,19,4,0,1,38,0,90,33,1,2)
    Moveset.HITBOX(5,1,0,0,43,249,120,1,1,19,4,0,1,38,0,90,33,1,2)
    Moveset.HITBOX(5,2,0,0,-82,100,122,1,1,16,3,0,1,34,0,88,40,1,2)
    Moveset.WAIT(11)
    Moveset.END_HITBOXES()
    Moveset.END()
}
"""
    for k,status in special.items():
        cmd='quiet' if k=='DRIVE' else k.lower()
        src+=f'Character.edit_action_parameters(OPTIMUS,{hex(status)},File.OPTIMUS_ANIM_{k},PrimeMoves.{cmd},0x1)\n'
        src+=f'Character.edit_action(OPTIMUS,{hex(status)},0x12,Prime.main_,0,Prime.physics_,Prime.map_)\n'
    for k,status in [('FALL_SPECIAL',0x3a),('LANDING_SPECIAL',0x3b)]:
        src+=f'Character.edit_action_parameters(OPTIMUS,{hex(status)},File.OPTIMUS_ANIM_{k},PrimeMoves.quiet,0x1)\n'
    for loc in ['air','ground']:
        for key,func in [('nsp','neutral'),('dsp','down'),('usp','up')]:
            src+=f'Character.table_patch_start({loc}_{key}, Character.id.OPTIMUS, 4)\ndw Prime.{func}_\nOS.patch_end()\n'
    (p/'Prime.asm').write_text(src)
    with (p/'main.asm').open('a') as f:f.write('\ninclude "./Prime.asm"\ninclude "./PrimeLook.asm"\n')
    change(p/'main.asm','// Human moves are installed per fighter. Keep inherited special dispatch and shield.','// Native shield and item compatibility, dedicated specials and panel selection.')
    change(p/'OptimusTaunt.asm','Moveset.AFTER(12)','Moveset.AFTER(12)\n    Moveset.VOICE_2(Optimus.FGM.KIND)')
    change(p/'OptimusTaunt.asm','// Original closed-fist challenge; preserve measured native60-clock/flag60.\n// Quiet gesture; no donor hand swap, attack or status hook.','// Acknowledgement. The right thumb is visible through the nod.')
    for name in ('attacks','grabs','combat','dash'):
        file=p/(name+'_data.asm')
        data=file.read_text().replace('18,-4,4,34','34,0,0,61').replace('18,-4,2,35','34,0,0,56')
        data=data.replace('28,-2,-2,55','31,0,0,77').replace('28,-2,5,55','31,0,0,77')
        if name=='attacks':
            data=data.replace('28,0,0,31,0,0,77,1,1,7','16,0,0,40,0,0,89,1,1,8')
            for joint,damage in [(10,3),(16,5)]:
                line=next(x for x in data.splitlines() if f'HITBOX({joint},0,0,34,0,0,' in x and f',1,1,{damage},' in x)
                data=data.replace(line,line+'\n'+line.replace(f'{joint},0,0,34,0,0,',f'{joint-1},1,0,56,0,0,'))
        if name=='combat':
            a=data.index('    dsmash:')
            b=data.index('    nair:',a)
            data=data[:a]+"""    dsmash:
    Moveset.END_HITBOXES()
    Moveset.WAIT(9)
    Moveset.SFX(0x006A)
    Moveset.WAIT(6)
    Moveset.SFX(Optimus.FGM.STEEL)
    Moveset.CREATE_GFX(10,13,48,0,0,0,0,0)
    Moveset.CREATE_GFX(16,13,48,0,0,0,0,0)
    Moveset.HITBOX(10,0,0,46,0,0,137,1,1,16,2,0,1,35,0,92,38,1,2)
    Moveset.HITBOX(16,1,0,46,0,0,137,1,1,16,2,0,1,35,0,92,142,1,2)
    Moveset.HITBOX(5,2,0,0,-87,0,143,1,1,14,2,0,1,34,0,85,68,1,2)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.END()
"""+data[b:]
            data=data.replace('28,0,0,31,0,0,77,1,1,14','16,0,0,37,0,0,95,1,1,19')
            data=data.replace('28,0,0,31,0,0,77,1,1,10','16,0,0,37,0,0,82,1,1,13')
            data=data.replace('16,0,0,34,0,0,61,1,1,14','16,0,0,34,0,0,84,1,1,16')
            line=next(x for x in data.splitlines() if 'HITBOX(16,0,0,37,0,0,95' in x)
            data=data.replace(line,line+'\n'+line.replace('16,0,0,37,0,0,95','15,1,0,48,0,0,90'))
            data=data.replace('Moveset.SFX(0x002B)','Moveset.SFX(Optimus.FGM.STEEL)')
        if name=='dash':data=data.replace('Actual MK4 forearm/palm','Cab guard forearm and fist').replace(',10,0,0,1,25',',13,0,0,1,27')
        if name=='grabs':
            for old,new in [('0x34,8,45,85,0,45,0','0x34,10,39,95,0,70,0'),
                            ('0x34,9,45,90,0,45,0','0x34,12,38,100,0,74,0')]:
                assert old in data,old
                data=data.replace(old,new)
        file.write_text(data)

def install(path,cfg):
    visual(path)
    sound(path,cfg)
    actions(path)
    cfg['num_costumes']=4
