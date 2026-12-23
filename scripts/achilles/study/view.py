"""Assemble the review from the same rigid triangles as the editable scene."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
from body import *
HERE=Path(__file__).resolve().parent
assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'

def images(views,ss=2):
    req=[{k:val*ss if k in ('width','height','ground','scale') else val for k,val in item.items()} for item in views]
    result=subprocess.run(['node','--v8-pool-size=1',str(HERE/'draw.js')],
            input=json.dumps([actors,req],separators=(',',':')).encode(),stdout=subprocess.PIPE,check=True)
    buff=result.stdout
    i=0
    for r in req:
        w,h=r['width'],r['height']
        img=Image.frombytes('RGBA',(w,h),buff[i:i+w*h*4])
        i+=w*h*4
        yield img.resize((w//ss,h//ss),Image.Resampling.LANCZOS)
    assert i==len(buff)

def label(d,xy,message,size,style='arialbd.ttf',color='#fff2d8',anchor='la'):
    font=ImageFont.truetype('C:/Windows/Fonts/'+style,size)
    d.text(xy,message,font=font,fill=color,anchor=anchor)

def shadow(canvas,x,y,r):
    d=ImageDraw.Draw(canvas)
    d.ellipse((x-r,y-11,x+r,y+11),fill='#111b2b')

def comparison():
    w,h=432,337
    canvas=Image.new('RGB',(w*3,992),'#172335')
    draw=ImageDraw.Draw(canvas)
    label(draw,(36,20),'Guard at the same scale',36,'cambriab.ttf')
    label(draw,(w*3-32,41),'R43  /  MODEL STUDY',15,color='#f5bc63',anchor='ra')
    views=[]
    for col,(idx,name) in enumerate([(1,'Achilles   /   R43'),(0,'Achilles   /   new'),(2,'Cú Chulainn   /   R43')]):
        x=w*col
        draw.rectangle((x+3,78,x+w-3,991),fill='#223249' if idx else '#273952')
        label(draw,(x+25,95),name,21,color='#ffc46a' if idx==0 else '#d8e5f4')
        for row,a in enumerate((-90,90)):
            off=(1 if a>0 else -1)*[118,0,95][idx]
            views.append(dict(id=idx,width=w,height=h,slot='Guard',angle=a,elevation=0,
                              ground=h-14,scale=.42,offset=off))
            draw.line((x+3,121+h*(row+1)-14,x+w-3,121+h*(row+1)-14),fill='#526686')
        label(draw,(x+25,822),'SMALL VIEW',14,color='#a9bcd5')
    for i,img in enumerate(images(views)):
        assert img.getbbox()[0]>0 and img.getbbox()[2]<w
        x=w*(i//2)
        canvas.paste(img,(x,121+h*(i%2)),img)
        small=img.resize((139,108),Image.Resampling.LANCZOS)
        canvas.paste(small,(x+57+178*(i%2),854),small)
    canvas.save(OUT/'comparison.png')

def cover():
    canvas=Image.new('RGB',(1640,938),'#162134')
    dr=ImageDraw.Draw(canvas)
    for y in range(115,833):
        t=(y-115)/718
        dr.line((0,y,1640,y),fill=(27+int(13*t),41+int(15*t),62+int(16*t)))
    label(dr,(55,23),'Achilles',58,'cambriab.ttf')
    label(dr,(1585,51),'SMASH REMIX + EXTRA     /     MODEL STUDY    01',18,color='#fac776',anchor='ra')
    shadow(canvas,408,807,164)
    shadow(canvas,1200,772,234)
    views=[dict(slot='Challenge',width=795,height=717,scale=.82,ground=691,angle=-29,elevation=3,heat=0,offset=-28),
           dict(slot='Pursuit',width=845,height=717,scale=.933,ground=698,angle=-84,elevation=3,heat=1,offset=-65)]
    for i,img in enumerate(images(views)):
        x,y,w,h=img.getbbox()
        assert x>0 and y>0 and w<img.width and h<img.height,(x,y,w,h)
        canvas.paste(img,(795*i,115),img)
    for i,(name,desc) in enumerate([('Challenge','0%   /   BRONZE'),('Pursuit','120%   /   FULL RAGE')]):
        x=407+796*i
        label(dr,(x,849),name,29,'cambriab.ttf',anchor='ma')
        label(dr,(x,891),desc,15,color='#ffbf69' if not i else '#ff8366',anchor='ma')
    canvas.save(OUT/'achilles.png')

def review():
    views=[dict(slot=slot,width=510,height=480,scale=.525,ground=449,angle=angle,heat=heat,offset=(70 if angle>0 else -70) if slot in ('Guard','Pursuit') else 0)
        for slot,heat in [('Guard',0),('Pursuit',1),('Fitting',0)] for angle in [-90,0,90]]
    canvas=Image.new('RGB',(1530,1440),'#233049')
    for i,img in enumerate(images(views)):
        canvas.paste(img,(510*(i%3),480*(i//3)),img)
    canvas.save(OUT/'review.png')

if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    model=Model()
    actors=[mesh(model)]
    print(len(model.vert),'verts',len(model.faces),'triangles')
    if '--ref' in sys.argv:
        import reference
        reference.export(OUT)
    actors.extend(json.loads((OUT/'references.json').read_bytes()))
    review()
    cover()
    comparison()
    page=(HERE/'viewer.html').read_text(encoding='utf8')
    page=page.replace('/*RASTER*/',(HERE/'draw.js').read_text(encoding='utf8'))
    (OUT/'index.html').write_text(page.replace('/*MODEL*/',json.dumps(actors[0],separators=(',',':'))),encoding='utf8')
