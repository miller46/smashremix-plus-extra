from review import *
def icons():
    pic=raster([actor(clips={'idle':decode('IDLE')})],[(0,'idle',10,-30)],960,.74,.94)[0]
    mask=np.array(pic)
    pic=pic.convert('RGBA')
    pic.putalpha(Image.fromarray(((mask[:,:,0]>55)|(mask[:,:,2]>94)).astype('uint8')*255))
    art=pic.crop((288,48,682,442))
    art.save(OUT/'portrait.png')
    for name,image,size in [('portrait',art,(32,32)),('portrait_flash',art,(32,32)),('hud',pic.crop((244,83,736,411)),(30,20))]:
        image=image.resize(size,Image.Resampling.LANCZOS)
        if 'flash' in name:
            from PIL import ImageEnhance
            image=ImageEnhance.Brightness(image).enhance(1.45)
        image.save(PKG/(name+'.png'))
    icon=Image.new('RGBA',(8,10))
    colors={'#':'#492524','o':'#ed942f','c':'#ffca68','i':'#fff4cd','t':'#33bbbd','b':'#211525'}
    for y,row in enumerate(('c..i..c.','.coooc..','.occco#.','#ocboco#','#occoocc','toociic#','t#ooiic.','toooii#.','.ocooc#.','.#..##..')):
        for x,c in enumerate(row):
            if c in colors:ImageDraw.Draw(icon).point((x,y),fill=colors[c])
    icon.save(PKG/'stock_icon_0.png')
