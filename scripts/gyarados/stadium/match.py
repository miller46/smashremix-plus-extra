"""Side-view checks with pose-local contacts and unmodified compiled color pointers."""
from review import *
from costumes import JOINTS
lease()
folder=OUT/sys.argv[1]
a=read(folder/'actor.json')
roster=read(folder/'roster.json')
contacts=read(folder/'contact.json')['routes']
previous=sorted((x for x in OUT.glob('G*/actor.json') if x.parent!=folder and x.stat().st_mtime<(folder/'actor.json').stat().st_mtime),key=lambda x:x.stat().st_mtime)
ref=ROOT/'artifacts/dragonite/stadium/D7/actor.json'
d7=read(ref) if ref.exists() else None
reference=next((f for f in previous if f.parent.name=='G4'),previous[0] if previous else None)
b=read(reference) if reference else d7 or a
prior=reference.parent.name if reference else 'Dragonite D7' if d7 else 'Unmarked'
font=ImageFont.truetype('segoeuib.ttf',16)
small=ImageFont.truetype('segoeui.ttf',14)
source=actor(True)
source['mesh']['scale']=a['mesh']['scale']
neutral=actor();neutral['mesh']['scale']=a['mesh']['scale']
poses_to_check=[(0,'rest',0,'Stadium'),(1,'rest',0,'Fitted'),
    (2,'IDLE',26,'Idle'),(2,'BEAM_GROUND',15,'Whirlpool'),
    (2,'FSMASH',18,'Crunch'),(2,'TURN',6,'Turn')]
inspect=[(i,s,t,angle) for i,s,t,_ in poses_to_check for angle in (0,-90,180)]
imgs=raster([source,neutral,a],inspect,310,.083,.83)
sheet(imgs,3,folder/'angles.png',[name+'  /  '+angle for _,_,_,name in poses_to_check for angle in ('front','side','back')])
poses=[a]+([d7] if d7 else [])
compare=raster(poses,[(i,'IDLE',26,-90) for i in range(len(poses))],512,.147,.75)
silhouette=compare[0].copy()
for y in range(512):
    silhouette.paste(silhouette.getpixel((0,y)),(0,y,512,y+1))
mask=Image.open(folder/'giga-mask.png')
dy=385-mask.getbbox()[3]
silhouette.paste('#95aac2',(0,dy,512,512+dy),mask)
compare.append(silhouette)
labels=['Giant Gyarados   /   '+folder.name]+(['Giant Dragonite   /   D7'] if d7 else [])+['Giga Bowser   /   silhouette']
for pic,label in zip(compare,labels):
    draw=ImageDraw.Draw(pic,'RGBA')
    draw.text((26,50),label,font=font,fill='#d5f4ff')
    y=384-.147*roster['GBOWSER']['idle_height']
    draw.line((0,y,512,y),fill=(152,232,255,119))
    draw.text((26,409),'Idle    /    frame 26    /    common scale',font=small,fill='#abbfd0')
sheet([x.crop((0,30,512,455)) for x in compare],len(compare),folder/'scale.png')
if previous:
    # Compare the transitions without hitbox overlays or animated camera moves.
    frames=[];sequence=[]
    for s,start,end,yaw in [('MENU_SELECTED',18,82,-23),('JAB_1',0,12,-90),('JAB_2',0,30,-90),
                            ('DSMASH',10,52,-74),('BAIR',0,43,-90),('AIR_JUMP_F',0,50,-77),('DTILT',0,32,-90),
                            ('USP_AIR',0,40,-80),('FALL_SPECIAL',0,32,-80),('LANDING_SPECIAL',0,22,-80)]:
        for t in range(start,end,3):
            frames.extend([(k,s,t,yaw) for k in (0,1)])
    tiles=raster([b,a],frames,394,.083,.75)
    for i in range(0,len(tiles),2):
        pic=Image.new('RGB',(788,300),'#15202d')
        title=ImageDraw.Draw(pic)
        for j,name in enumerate([prior,folder.name]):
            pic.paste(tiles[i+j].crop((0,34,394,334)),(394*j,0))
            _,s,t,yaw=frames[i+j]
            title.text((394*j+17,12),name+'     /     '+s.replace('_',' ')+'   '+str(t),font=font,fill='#8fe4ff' if j else '#bdc8d8')
        sequence.append(pic)
    sequence[0].save(folder/'polish.gif',save_all=True,append_images=sequence[1:],duration=50,loop=0,disposal=1)
    sheet(sequence[2::7],1,folder/'polish.png')
prior_boxes=read(OUT/prior/'contact.json')['routes'] if reference else {}
scale=.074
floor=256
frames=[]
for s,t in [('IDLE',26),('JAB_1',6),('USMASH',13),('USMASH',17),('DTILT',9),('FSMASH',18),('BAIR',11),('BEAM_GROUND',11),('BEAM_GROUND',27),('USP_GROUND',10),('RAGE_GROUND',15)]:
    frames.extend([(k,s,t,-90) for k in (0,1)])
images=raster([b,a],frames,432,scale,floor/432)
for (k,s,t,_),im in zip(frames,images):
    d=ImageDraw.Draw(im,'RGBA')
    name={'RAGE_GROUND':'Hydro Pump (mouth)','BEAM_GROUND':'Whirlpool','USP_GROUND':'Waterfall','BAIR':'Back air','USMASH':'Up Smash','JAB_1':'Jab','DTILT':'Down tilt','FSMASH':'Forward Smash','IDLE':'Idle'}[s]
    d.text((18,66),(folder.name if k else prior)+'     /     '+name+'     '+str(t),font=font,fill='#89e9ff' if k else '#b4c1cf')
    if s=='IDLE':
        y=floor-scale*roster['GBOWSER']['idle_height']
        d.line((15,y,417,y),fill=(170,228,250,150))
        d.text((18,y-20),'Giga Bowser',font=small,fill='#aceaff')
    else:
        def circle(y,z,r,rgb):
            x=216+scale*z;y=floor-scale*y;r*=scale
            d.ellipse((x-r,y-r,x+r,y+r),outline=(*rgb,226),fill=(*rgb,31),width=2)
        for z,y,r,_ in dict((contacts if k else prior_boxes).get(s,dict(hits=[]))['hits']).get(t,[]):circle(y,z,r,(255,181,89))
        for x,y,z,r in roster['MARIO']['frames'][0]:circle(y,450-z,r,(84,243,255))
        d.text((18,360),'Gold   /   attack       Cyan   /   standing Mario',font=small,fill='#afc7d9')
sheet([im.crop((0,54,432,390)) for im in images],2,folder/'match.png')
# Reconstruct the alternative tiles by following the actual per-joint display lists.
from scripts.blitz_humanoid.profile import target
m=read(OUT/'model.json')
blob=(PKG/'character.bin').read_bytes()
tables=read(folder/'presentation.json')['costumes']
def tiles(at):
    while blob[at]!=0xdf:
        if blob[at]==0xfd:yield target(blob,at+4)
        at+=8
variants=[]
for row in tables:
    replacements={}
    for base,alt in zip(tables[0],row):
        for old,new in zip(tiles(base),tiles(alt),strict=True):
            assert replacements.setdefault(old,new)==new
    actor=dict(mesh=dict(a['mesh'],atlas=list(a['mesh']['atlas'])),clips={'IDLE':a['clips']['IDLE']})
    for i,tile in enumerate(m['textures']):
        at=replacements.get(tile['offset'],tile['offset'])
        q=np.frombuffer(blob[at:at+tile['bytes']],'>u2')
        rgb=np.stack([((q>>j)&31)*255//31 for j in (11,6,1)],-1)
        rgb[(q&1)==0]=[255,0,255]
        actor['mesh']['atlas'][i]=dict(actor['mesh']['atlas'][i],rgb=b64(rgb,'B'))
    variants.append(actor)
sheet(raster(variants,[(i,'IDLE',30,-57) for i in range(4)],350,.117,.8),2,folder/'colors.png')
