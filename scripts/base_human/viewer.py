"""Publish a self-contained motion comparison, including all the shared slots."""
import json
from pathlib import Path
import shutil

from PIL import Image,ImageDraw,ImageFont

from review import RASTER, render, sheet, read


def publish(out,meta,version):
    dest = out/version
    build = read(dest/'build.json')
    page = Path(__file__).with_name('viewer.html').read_text(encoding='utf8')
    m = dict(meta,width=402,height=440,ground=407,scale=.415)
    # Store each clip once. The renderer takes private Float32 views.
    bodies = {}
    actors = []
    for a in meta['actors']:
        slots = {}
        bindings = read(out/'fighters'/a['name']/'animation_sources.json')
        for k,v in a['clips'].items():
            name = 'REST' if k=='REST' else bindings[k]['action']
            bodies[name] = v
            slots[k] = name
        actors.append(dict(a,clips=slots))
    payload = dict(m,actors=actors,bodies=bodies,build=build)
    page = page.replace('H03',version).replace('/*raster*/',RASTER.read_text()).replace('/*bundle*/',json.dumps(payload,separators=(',',':')))
    (dest/'index.html').write_text(page,encoding='utf8')
    for name in ['source.png','fitted.png','lineup.png','contact.png','motion-checks.json']:
        shutil.copyfile(out/name,dest/name)
    sheet(dest/'moves.png',meta,[('WALK_FAST',15,-90),('RUN',11,-90),('FALL',11,-90),
                                 ('TAUNT',23,-62),('THROW_F',15,-90)],width=232,height=269,scale=.267)
    # Three native ticks per frame. All clips play at their nominal 60 tick clock.
    m.update(width=246,height=286,scale=.28,ground=262)
    demo = [('IDLE',39),('JAB_1',20),('JAB_2',26),('FTILT',32),('CROUCH',8),
            ('CROUCH_IDLE',21),('CROUCH_END',8),('WALK_FAST',64),('RUN',60),('RUN_BRAKE',30),
            ('JUMP_SQUAT',11),('JUMP_F',35),('FALL',42),('LANDING_LIGHT',11),('TAUNT',60)]
    frames = []
    for slot,duration in demo:
        n = meta['actors'][0]['clips'][slot]['n']-1
        subset = dict(m,actors=[dict(a,clips={slot:a['clips'][slot]}) for a in m['actors']])
        samples = [(k,slot,t%n,-75 if slot=='TAUNT' else -90) for t in range(0,duration,3) for k in range(3)]
        images = render(subset,samples)
        for i in range(0,len(images),3):
            pic = Image.new('RGB',(738,330),'#101722')
            d = ImageDraw.Draw(pic)
            for k,(name,tint) in enumerate([('CORE','#ff8176'),('TALL','#55dbc0'),('STOUT','#9eb9ff')]):
                pic.paste(images[i+k],(k*246,0))
                d.text((123+246*k,20), name,fill=tint,font=ImageFont.truetype('arialbd.ttf',14),anchor='mm')
            caption = slot.replace('_',' ').title()
            d.text((369,307),caption+'    /    '+version+'    /    In-place preview',anchor='mm',fill='#dce6f4',font=ImageFont.truetype('arial.ttf',16))
            frames.append(pic)
    frames[0].save(dest/'motion.gif',save_all=True,append_images=frames[1:],loop=0,duration=50,optimize=False)
    print('Side by side',len(frames),'frames',len(bodies),'editable clips including rest')
