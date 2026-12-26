"""Generate the court commands and player-specific UI. No shared runtime patches."""
import json
import struct
from .timing import KIT,JABS
from .call import install
from smashremix_extra.character.gen_nameplate import generate_css_nameplate,generate_1p_name_image

def commands(grip):
    lines=['// Joint 4 is the non-rotating body root. The two low hitboxes follow the hardwood.',
           'scope RodmanKitData {']
    def command(s):lines.append('    '+s)
    def start(k):
        command(k.lower()+':')
        command('Moveset.END_HITBOXES()')
        command('dw 0x58000000')
    def end(left):
        command('Moveset.END_HITBOXES()')
        command(f'Moveset.WAIT({left})')
        command('dw 0x58000001')
        command('Moveset.END()')
    def hit(i,bone,x,y,z,size,dmg,angle,base,kbg,level):
        command(f'Moveset.HITBOX({bone},{i},0,{x},{y},{z},{size},1,1,{dmg},0,0,1,{base},0,{kbg},{angle},0,{level})')
    for k,(n,a,b,dmg,hands) in JABS.items():
        start(k)
        command(f'Moveset.WAIT({a})')
        command('Moveset.SFX(0x002B)')
        last=k=='JAB_3'
        for i,point in enumerate(hands):
            hit(i,*point,dmg,39 if last else 69,31 if last else 11,78 if last else 32,2 if last else 1)
        command(f'Moveset.WAIT({b-a})')
        end(n-b)
    for side in ('GROUND','AIR'):
        k='BOXOUT_'+side
        start(k)
        n,m=KIT[k]
        command('Moveset.WAIT(9)')
        command('Moveset.SFX(0x002B)')
        command('Moveset.WAIT(4)')
        hit(0,16,*grip,112,13,270 if side=='AIR' else 68,35,82,2)
        hit(1,15,46,0,0,71,13,270 if side=='AIR' else 68,35,82,2)
        command('Moveset.WAIT(3)')
        command('Moveset.SFX(RodmanSounds.FGM.BOUNCE)')
        command('Moveset.SCREEN_SHAKE(0)')
        # Same hit group as the descending ball. No second full-strength hit.
        hit(2,4,0,-338,148,158,13,68,35,82,2)
        if side=='GROUND':hit(3,4,0,-338,-142,151,13,108,35,82,2)
        command('Moveset.WAIT(4)')
        end(n-m['HIT_OFF'])
    command('inactive:')
    command('Moveset.END_HITBOXES()')
    command('Moveset.END()')
    return '\n'.join(lines+['}',''])

def runtime(code):
    def change(a,b):
        nonlocal code
        assert code.count(a)==1,a
        code=code.replace(a,b)
    change('lli t2,9\n        b _window\n        lli t3,17','lli t2,8\n        b _window\n        lli t3,13')
    change('lli t2,11\n        lli t3,21','lli t2,9\n        lli t3,14')
    change('made at17/21 is retained for main18/22; a new press at18/22 is too late.',
           'made through 13/14 is retained for main 14/15. Held A does not queue.')
    change('lli t0,30\n        mtc1 t0,f6','lli t0,19\n        mtc1 t0,f6')
    change('''        lw a0,0x18(sp)
        lw ra,0x1C(sp)
        addiu sp,sp,0x20
        j RodmanBasketball.physics_
        nop''','''        lw a0,0x18(sp)
        lw t0,0x14C(v0)
        beqz t0,_ordinary
        nop
        lw t0,0x24(v0)
        lli t1,0xE9
        bne t0,t1,_ordinary
        nop
        // One committed dive window. Retain native gravity, collision and spent jumps.
        lw t0,0x78(a0)
        lui t1,0x4120 // tick 10
        sltu t2,t0,t1
        bnez t2,_ordinary
        lui t1,0x41A0 // tick 20
        sltu t2,t0,t1
        beqz t2,_ordinary
        nop
        jal RodmanBasketball.physics_
        sw v0,0x14(sp)
        jal box_actor_
        lw a0,0x18(sp)
        lw t0,0x14(sp)
        bne t0,v0,_end
        nop
        lw t0,0x14C(v0)
        beqz t0,_end
        nop
        lw t0,0x24(v0)
        lli t1,0xE9
        bne t0,t1,_end
        lui t2,0xC290 // -72 units per tick
        b _end
        sw t2,0x4C(v0)
        _ordinary:
        lw ra,0x1C(sp)
        addiu sp,sp,0x20
        j RodmanBasketball.physics_
        nop''')
    return code

def files(pkg,old,verify):
    def save(name,s):(pkg/name).write_text(s.rstrip()+'\n',encoding='utf8',newline='\n')
    generate_css_nameplate('RODMAN',str(pkg/'nameplate.png'))
    width=generate_1p_name_image('RODMAN',str(pkg/'nameplate_singleplayer.png'))
    save('config.yaml',(old/'config.yaml').read_text().replace('alt_name_width: 31',f'alt_name_width: {width}')
         .replace('Mute donor actor voice while authentic Rodman audio is pending.','Keep donor actor voices muted. The name call has its own bank entry.'))
    install(pkg,verify)
    save('RodmanKit.asm',runtime((old/'RodmanKit.asm').read_text()))
    save('main.asm',(old/'main.asm').read_text().replace('Original finite box-out + delayed queued basketball jabs.',
          'Down B uses the existing BOXOUT slots for the two-hand slam and dive.'))
    grip=[int(x) for x in (pkg/'moves_data.asm').read_text().split('ball_grip:')[1].split('float32 ')[1].splitlines()[0].split(',')]
    save('kit_data.asm',commands(grip))
    info=json.loads((pkg/'foundation.json').read_bytes())
    updated=[k for k,c in info['clips'].items() if c['action'].startswith('COURT_P9_')]
    for k,(n,marks) in KIT.items():
        c=info['clips'][k]
        assert dict(c['markers'])==marks and c['report']['duration_ticks']==n
    assert len(grip)==3
    save('court.json',json.dumps(dict(phase=6,bindings=80,routes=95,changed=updated,grip=grip),indent=2))
