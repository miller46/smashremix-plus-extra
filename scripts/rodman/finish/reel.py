"""A small 20 fps flipbook sampled every third game tick, with native playback timing."""
from PIL import Image,ImageDraw,ImageFont
from scripts.rodman.foundation.review import render

def make(out,actors):
    plan=[('IDLE',-48,'Guard'),('DASH',-81,'First step'),('RUN',-81,'Pursuit'),('RUN',-81,'Pursuit'),
          ('DASH_ATTACK',-75,'Drive'),('USMASH',-44,'Rebound'),('DUNK_GROUND',-62,'Slam'),
          ('TAUNT',-18,'Louder'),('MENU_VICTORY_2',-8,'Check the hair')]
    if 'BOXOUT_GROUND' in actors[0]['clips'] and 'DASH_ATTACK' in actors[0]['clips']:
        plan=[('BOXOUT_GROUND',-65,'Floor slam'),('BOXOUT_AIR',-42,'Dive'),
              ('JAB_1',-64,'Strip'),('JAB_2',-64,'Cross'),('JAB_3',-64,'Shove'),
              ('PASS_GROUND',-58,'Pass'),('JUMP_F',-72,'Rise'),('FALL',-72,'Descent'),
              ('DUNK_GROUND',-58,'Dunk'),('FALL_SPECIAL',-58,'Follow-through'),
              ('LANDING_SPECIAL',-58,'Stick the landing')]
    title=ImageFont.truetype('arialbd.ttf',17)
    small=ImageFont.truetype('arialbd.ttf',12)
    frames=[]
    for k,angle,label in plan:
        clip=actors[1]['clips'][k]
        ticks=range(0,clip['n']-1,3)
        end=19 if k.startswith('BOXOUT') else 20 if k.startswith('DUNK') else 12 if k.startswith('PASS') else 0
        images=render(actors,[(3 if 2<=t<end else 1,k,t,angle)
                              for t in ticks],356,346,.337,314)
        for t,im in zip(ticks,images):
            card=Image.new('RGB',(356,386),'#0c131e')
            card.paste(im,(0,40))
            pen=ImageDraw.Draw(card)
            pen.text((16,20),label,font=title,anchor='lm',fill='#fff9eb')
            pen.text((339,20),'91   /   RODMAN   '+out.name,font=small,anchor='rm',fill='#b8f365')
            pen.rectangle((0,383,max(1,int(355*t/(clip['n']-1))),385),fill='#b8f365')
            frames.append(card.quantize(192,method=Image.Quantize.FASTOCTREE))
    frames[0].save(out/'court.gif',save_all=True,append_images=frames[1:],duration=50,loop=0,optimize=False)
