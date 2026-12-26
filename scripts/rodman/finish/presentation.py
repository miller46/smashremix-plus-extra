"""Actor-specific hair, roster pixel lettering, menu, results and court audio."""
import json
from pathlib import Path
from PIL import Image,ImageDraw
from .arena import sounds
from .colors import SWATCHES

HERE=Path(__file__).resolve().parent

def interface(pkg):
    glyphs=[[14,9,9,14,10,9,9],[6,9,9,9,9,9,6],[14,9,9,9,9,9,14],
            [17,27,31,21,17,17,17],[6,9,9,15,9,9,9],[9,13,13,11,11,9,9]]
    for small in (True,False):
        s=1 if small else 2
        im=Image.new('RGBA',(32,12) if small else (72,16))
        pen=ImageDraw.Draw(im)
        x=1 if small else 4
        for i,rows in enumerate(glyphs):
            w=5 if i==3 else 4
            for j,row in enumerate(rows):
                for bit in range(w):
                    if row&(1<<(w-bit-1)):
                        u=x+s*bit+(6-j)//3*(s-1);v=(2 if small else 1)+j*s
                        pen.rectangle((u,v,u+s-1,v+s-1),'white')
            x+=s*(w+1)
        im.save(pkg/('nameplate_singleplayer.png' if small else 'nameplate.png'))
    hud=Image.new('RGBA',(27,17))
    d=ImageDraw.Draw(hud)
    d.ellipse((10,0,26,16),fill='white')
    for y,x in ((4,5),(7,0),(10,3),(13,7)):d.line((x,y,11,y),fill='white',width=2)
    d.line((18,0,18,16),fill=0)
    d.line((10,8,26,8),fill=0)
    d.line([(13,2),(15,5),(15,11),(13,14)],fill=0)
    d.line([(23,2),(21,5),(21,11),(23,14)],fill=0)
    hud.save(pkg/'hud.png')
    for i,color in enumerate(SWATCHES):
        rows=['..hhhh..','.hHHHHh.','hHHHHHHh','hHssssHh','hsffffsh','sfkkfkfs',
              '.sfssfs.','.sdwwds.','..sffs..','...ss...']
        icon=Image.new('RGBA',(8,10))
        colors={'h':tuple(121*z for z in color),'H':tuple(255*z for z in color),
                'f':(199,125,74),'s':(106,53,27),'d':(61,28,18),'k':(26,14,11),'w':(251,241,208)}
        for j,row in enumerate(rows):
            for x,ch in enumerate(row):
                if ch!='.':icon.putpixel((x,j),colors[ch])
        icon.save(pkg/f'stock_icon_{i}.png')

def present(pkg,text,rules):
    def write(s,data):(pkg/s).write_text(data,encoding='utf8',newline='\n')
    def rule(stem):return (rules/(stem+'.asm')).read_text().replace('HUMANOID','RODMAN').replace('Humanoid','Rodman')
    interface(pkg)
    sounds(pkg)
    src=HERE.parents[2]/'extra_characters'
    cfg=(src/'_RodmanRebound/Rodman/config.yaml').read_text()
    bank=['announcer','bounce','squeak']
    opts='sounds:\n'+''.join(f'  "7F8{i}": {k}\n' for i,k in enumerate(bank,1))
    opts+='announcer_fgm: "7F81"\nsounds_special:\n'
    for i in range(1,4):
        opts+='  "7F8%d": {sample_rate: 16000, fgm_type: VOICE, reverb: 0, length: -1, loop: false}\n'%i
    opts+='singleplayer:\n  alt_name_width: 31\n'
    write('config.yaml',cfg.replace('files: [[',opts+'files: [['))
    heads=json.loads((pkg.parent/'heads.json').read_text())
    hair=(HERE/'hair.asm').read_text().replace('@DELTAS@',','.join(str(x-103664) for x in heads))
    write('hair.asm',hair)
    hook=(src/'Blitz/additions/uniforms.yaml').read_text()
    write('additions/hair.yaml',hook.replace('blitz-per-actor-uniforms','rodman-hair').replace('BLITZ','RODMAN')
          .replace('BlitzUniforms','RodmanHair'))
    text='scope RodmanSounds {\n}\n'+text+'include "./hair.asm"\n'
    for i,k in enumerate(['TEETER','TEETER_START']+[f'HURT_{j}_{amount}' for j in ('HIGH','MID','LOW','AIR') for amount in (1,2,3)],0x23):
        text+=f'Character.edit_action_parameters(RODMAN,{hex(i)},File.RODMAN_ANIM_{k},-1,0x1)\n'
    for i,k in [(0x54,'CATCH'),(0x55,'WAIT')]:
        text+=f'Character.edit_action_parameters(RODMAN,{hex(i)},File.RODMAN_ANIM_CLIFF_{k},-1,0x40000001)\n'
    for i,k in [(1,'VICTORY_1'),(2,'VICTORY_2'),(3,'VICTORY_3'),(5,'LOSE')]:
        text+=f'Character.edit_menu_action_parameters(RODMAN,{i},File.RODMAN_ANIM_MENU_{k},RodmanBasketball.empty_moveset,0x1)\n'
    entry=rule('HumanoidEntrance')
    text+=entry[entry.index('scope RodmanEntrance'):].replace('Moveset.SET_FLAG(2)',
        'Moveset.SET_FLAG(2)\n    Moveset.AFTER(18)\n    Moveset.SFX(RodmanSounds.FGM.SQUEAK)')+'\n'
    taunt=rule('HumanoidTaunt')
    text+=taunt[taunt.index('scope RodmanTaunt'):].replace('Moveset.AFTER(12)',
        'Moveset.AFTER(6)\n    Moveset.SFX(RodmanSounds.FGM.SQUEAK)')+'\n'
    for name in ['dash_data.asm','combat_data.asm']:
        code=(pkg/name).read_text()
        if name.startswith('dash'):code=code.replace('Moveset.WAIT(8)','Moveset.WAIT(2)\n    Moveset.SFX(RodmanSounds.FGM.SQUEAK)\n    Moveset.WAIT(6)')
        else:
            code=code.replace('Moveset.SFX(0x002B)','Moveset.SFX(RodmanSounds.FGM.BOUNCE)',2)
        write(name,code)
    return text

def boards(rows,checks):
    for title,keys,a in [('show',['ENTRY_START','ENTRY_END','TAUNT','MENU_SELECTED'],-25),
                         ('results',['MENU_VICTORY_1','MENU_VICTORY_2','MENU_VICTORY_3','MENU_LOSE'],-8),
                         ('edge',['CLIFF_CATCH','CLIFF_WAIT','TEETER_START','TEETER'],-68),
                         ('hits',[k for k in checks if k.startswith('HURT_') and k.endswith('3')],-67)]:
        rows(title,[(k,a,[round(checks[k]['duration']*j/5) for j in range(5)]) for k in keys])
