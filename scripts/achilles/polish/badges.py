"""Produce native-sized menu and HUD artwork from the winged spear and A08 rig."""
import view
from PIL import Image,ImageDraw
from stage import OUT,DEST
import math

def wing(css):
    w,h=(64,48) if css else (28,28)
    size=8
    im=Image.new('L',(w*size,h*size))
    draw=ImageDraw.Draw(im)
    r=(22 if css else 13.8)*size
    white=144 if css else 255
    def pt(x,y):
        return (40 if css else 14)*size+r*x/110,h*4+r*y/110
    def shape(coords):
        draw.polygon([pt(*q) for q in coords],fill=white)
    draw.ellipse([pt(-110,-110),pt(110,110)],outline=white,width=round(.091*r))
    shape([(0,-91),(24,-39),(9,-43),(9,61),(0,83),(-9,61),(-9,-43),(-24,-39)])
    for s in (-1,1):
        def vane(xy):shape([(s*x,y) for x,y in xy])
        vane([(19,-24),(81,-45),(66,-20),(19,-3)])
        vane([(19,8),(74,-13),(54,15),(19,27)])
        vane([(19,39),(56,26),(37,48),(19,57)])
    return im.resize((w,h),Image.Resampling.LANCZOS)

def stock():
    # Single CI4 silhouette. Honey crest, dark eye slit and bronze cheek piece.
    colors=dict(k='281725',b='86401b',c='ce6524',a='f6a139',g='ffca53',w='fff1ac',
                s='ffb567',l='ffda92',e='fffbe1',r='ad3c22')
    rows=['..kgwwk.','.kgwwgak','kwwgaabk','kgcgwwwk','.kkbbkkk','.kgklesk','.kakbbsk','.kbksllk','..kbkrk.','.kgcbkgk']
    pic=Image.new('RGBA',(8,10))
    for y,row in enumerate(rows):
        for x,k in enumerate(row):
            if k!='.':pic.putpixel((x,y),tuple(bytes.fromhex(colors[k]))+(255,))
    return pic

def paint(actor):
    view.actors=[actor]
    head=actor['frames']['SELECTED37'][8]
    x,y,z=[q[3] for q in head]
    a=-37
    rad=math.radians(a)
    span=169
    unit=32/span
    opts=dict(width=32,height=32,angle=a,slot='SELECTED37',elevation=0,
            ground=16+(y+49)*unit,scale=unit,offset=-x*math.cos(rad)+z*math.sin(rad)-4)
    pics={}
    for j,im in enumerate(view.images([dict(opts,heat=0),dict(opts,heat=1)],ss=10)):
        bg=Image.new('RGBA',(32,32))
        d=ImageDraw.Draw(bg)
        for i in range(32):
            d.line((0,i,31,i),fill=(31+i,44+i,68+i) if not j else (255,233-i,168-i*2))
        bg.alpha_composite(im)
        pics['portrait_flash' if j else 'portrait']=bg
    pics.update(stock_icon_0=stock(),hud=wing(False),series_logo=wing(True))
    for k,img in pics.items():img.save(DEST/(k+'.png'))
    art=Image.new('RGB',(920,231),'#152436')
    pen=ImageDraw.Draw(art)
    for (k,img),x,scale,label in zip(pics.items(),[18,200,393,531,728],[5,5,14,6,3],
                                 ['Portrait','Rage flash','Stock','HUD','Select']):
        thumb=img.resize((img.width*scale,img.height*scale),Image.Resampling.NEAREST)
        art.paste(thumb,(x,184-thumb.height),thumb if img.mode=='RGBA' else None)
        view.label(pen,(x,194),label,16,color='#ffcc80')
    art.save(OUT/'icons.png')
    return [k+'.png' for k in pics]
