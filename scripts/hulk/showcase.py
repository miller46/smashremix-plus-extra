"""Review the menu art and a short nominal-speed reel of packed poses."""
import json
import os
import sys
from PIL import Image, ImageDraw, ImageFont
from display import WORK,read,render


def showcase(out):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    actor=read(out/'actor.json')
    info=read(out/'candidate/build.json')
    caption=ImageFont.truetype('arialbd.ttf',15)
    title=ImageFont.truetype('impact.ttf',26)
    screen=Image.new('RGB',(424,152),'#17201e')
    d=ImageDraw.Draw(screen)
    d.text((16,10),'HULK    /    '+info['version'],fill='#b2ea60',font=title)
    built=WORK/'workspace/build/extra_characters/Hulk'
    for name,x,y in [('portrait',20,50),('portrait_flash',64,50),('nameplate',108,59),
                  ('hud',186,55),('nameplate_singleplayer',226,60),
                  *[(f'stock_icon_{i}',275+18*i,60) for i in range(4)]]:
        im=Image.open(built/(name+'.png')).convert('RGBA')
        screen.paste(im,(x,y),im)
    d.text((18,100),'Character select   /   HUD   /   Stock colors',fill='white',font=caption)
    d.text((18,122),'Original pixel sizes before packing',fill='#b9c8d5',font=caption)
    screen.save(out/'menu.png')
    sequence=[('MENU_SELECTED','Select',-16),('IDLE','Guard',-77),('RUN','Run',-85),
              ('JAB_1','A',-80),('JAB_2','A   A',-80),('NSP_GROUND','B   /   Thunderclap',-43),
              ('DSP_GROUND','Down B   /   Ground smash',-56),('USP_GROUND','Up B   /   Rising fist',-64),
              ('FALL_SPECIAL','Special fall',-64),('LANDING_SPECIAL','Landing',-64),
              ('MENU_VICTORY_1','Victory',-18)]
    frames=[]
    for k,label,angle in sequence:
        n=actor['clips'][k]['n']-1
        end={'IDLE':56,'RUN':60,'JAB_1':12,'FALL_SPECIAL':17}.get(k,n)
        w,h=356,300
        pics=render(dict(actors=[actor],width=w,height=h,ground=284,scale=.235 if k.startswith('NSP') else .276),
                    [(0,k,i%n,angle) for i in range(end)])
        for i,pic in enumerate(pics):
            card=Image.new('RGB',(w,h+48),'#15201d')
            card.paste(pic,(0,48))
            d=ImageDraw.Draw(card)
            d.text((16,6),'HULK',font=title,fill='#beef67')
            d.text((w-16,23),label,font=caption,anchor='rm',fill='white')
            d.rectangle((0,h+45,w*(i+1)/end,h+47),fill='#beef67')
            frames.append(card.quantize(colors=128,method=Image.Quantize.FASTOCTREE))
    frames[0].save(out/'reel.gif',save_all=True,append_images=frames[1:],loop=0,
                   duration=[[20,10,20][i%3] for i in range(len(frames))],optimize=False)


if __name__=='__main__':
    showcase(WORK/sys.argv[1])
