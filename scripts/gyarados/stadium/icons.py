from review import *
def icons():
    pic=raster([actor(clips={'idle':decode('IDLE')})],[(0,'idle',10,-17)],960,.74,.94)[0]
    mask=np.array(pic)
    pic=pic.convert('RGBA')
    pic.putalpha(Image.fromarray(((mask[:,:,0]>55)|(mask[:,:,2]>94)|((mask[:,:,0]>24)&(mask[:,:,2]<20))).astype('uint8')*255))
    art=pic.crop((399,212,849,662))
    art.save(OUT/'portrait.png')
    for name,image,size in [('portrait',art,(32,32)),('portrait_flash',art,(32,32)),('hud',pic.crop((336,241,906,621)),(30,20))]:
        image=image.resize(size,Image.Resampling.LANCZOS)
        if 'flash' in name:
            from PIL import ImageEnhance
            image=ImageEnhance.Brightness(image).enhance(1.45)
        image.save(PKG/(name+'.png'))
    icon=Image.new('RGBA',(8,10))
    colors={'#':'#133954','o':'#2788c0','c':'#6fcffd','i':'#fff4cd','t':'#fa6e77','b':'#410d33'}
    for y,row in enumerate(('...c....','c..o..c.','.cocooc.','.oci#oc.','iocoooii','icoiiic.','i#ibbi#.','.#ibbi#.','..itti#.','...ii#..')):
        for x,c in enumerate(row):
            if c in colors:ImageDraw.Draw(icon).point((x,y),fill=colors[c])
    icon.save(PKG/'stock_icon_0.png')
