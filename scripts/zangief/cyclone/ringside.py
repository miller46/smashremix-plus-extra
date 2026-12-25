"""Compare prior and current packed poses using the identical camera and partner."""
from pair import *
from scripts.zangief.cyclone import review
from PIL import ImageFont

SETS=[
 ('SPD_HOLD','Spinning Piledriver','NEUTRAL B','Watch the lift, one full turn, then the seated impact.'),
 ('THROW_F','Shoulder Toss','GRAB  /  FORWARD','Watch the opponent load across his shoulder, then follow both hands through the pop.'),
 ('THROW_B','German Suplex','GRAB  /  BACK','Track the waist lock and the opponent’s boots as he rolls back into the bridge.'),
 ('FAIR','Dropkick','FORWARD AIR','Look down the shoulder and hip lines during ticks 9–20. Turn the camera to see both boots.')]

def roster(v,arc):
    a=np.load(D/v/'pair.npz')
    mesh=geometry(D/v/'Zangief')
    other=raster.mesh(ROOT/'artifacts/base-human','Tall')[0]
    both=paired_view.combined(mesh,other,a['GRAB_PULL'])
    both['clips']={}
    solo=dict(mesh=mesh,clips={})
    for k,*_ in SETS:
        w=a[k].copy()
        if k=='FAIR':
            w=w[:,:,[2,1,0]]
            w[:,:,2]*=-1
            solo['clips'][k]=dict(world=raster.floats(w),n=len(w))
        else:
            if k=='SPD_HOLD':
                w=w[:len(arc)]
                assert len(w)==len(arc)
                w[:,:,1,3]+=arc[:,None]
            else:w=np.concatenate([a['GRAB_PULL'],w])
            both['clips'][k]=dict(world=raster.floats(w),n=2*len(w))
    return both,solo

def save(v,previous):
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    out=D/v
    arc=np.load(out/'pair.npz')['arc']
    actors=[*roster(v,arc),*roster(previous,arc)]
    info=[]
    for k,title,control,hint in SETS:
        solo=k=='FAIR'
        count=actors[int(solo)]['clips'][k]['n']//(1 if solo else 2)
        scale=dict(FAIR=.64,SPD_HOLD=485/(max(arc)+1090),THROW_F=.467,THROW_B=.432)[k]
        info.append(dict(title=title,input=control,hint=hint,n=count,pair=not solo,slot=k,
                         start=15 if k.startswith('THROW_') else 0,scale=scale))
    meta=dict(actors=actors,width=720,height=570,ground=537,list=info)
    html=Path(__file__).with_name('ringside.html').read_text(encoding='utf8')
    html=html.replace('@@raster',raster.RASTER.read_text()).replace('@@data',json.dumps(meta,separators=(',',':')))
    (out/'Ringside.html').write_text(html.replace('@@version',v),encoding='utf8')
    # The GIFs use every tick at quarter speed, plus a pause at contact.
    beats=[];reels=[]
    for i,item in enumerate(info):
        k=item['slot'];n=item['n'];solo=int(not item['pair']);stride=2-solo
        shots=[(solo,k,j*stride,0) for j in range(n)]
        pics=[]
        for start in range(0,n,12):
            batch=shots[start:start+12]
            pics.extend(raster.render(dict(actors=actors[:2],width=440,height=360,ground=338,
                        scale=item['scale']*.613,studio=False),batch))
        duration=[70,60,70]*(n//3+1);duration[n-1]+=390
        pics[0].save(out/(k+'.gif'),save_all=True,append_images=pics[1:],duration=duration[:n],loop=0,disposal=2)
        times=[[3,10,19,n-1],[19,24,27,31],[20,25,29,33],[4,9,15,20]][i]
        shots=[(id+solo,k,t*stride,0) for id in (2,0) for t in times]
        pair=raster.render(dict(actors=actors,width=258,height=216,ground=201,
                           scale=item['scale']*.36,studio=False),shots)
        for j,pic in enumerate(pair):
            label=(previous if j<4 else v)+'   '+item['title']+'   '+str(times[j%4]-item['start'])
            ImageDraw.Draw(pic).text((5,4),label,font=ImageFont.truetype('arialbd.ttf',13),fill='#9ac7e2' if j<4 else '#ffca66')
        beats+=pair
        reels.append(pics)
    board(beats,4).save(out/'compare.png')
    # A single silent loop for the handoff. Keep the finish of the shorter
    # throws on screen while the kick retracts.
    titles=ImageFont.truetype('arialbi.ttf',21)
    inputs=ImageFont.truetype('arialbd.ttf',13)
    loop=[]
    n=max(map(len,reels))
    for tick in range(n):
        page=Image.new('RGB',(892,794),'#0b1018')
        draw=ImageDraw.Draw(page)
        for col in range(4):
            x,y=(col%2)*448,(col//2)*399
            reel=reels[col]
            page.paste(reel[min(tick,len(reel)-1)],(x+2,y+35))
            draw.rectangle((x+3,y+7,x+6,y+27),fill='#ed4a34')
            draw.text((x+15,y+4),info[col]['title'].upper(),font=titles,fill='#fff3da')
            draw.text((x+430,y+16),info[col]['input'],font=inputs,anchor='rm',fill='#ffca66')
            draw.rectangle((x+2,y+394,x+2+int(439*min(1,(tick+1)/len(reel))),y+395),fill='#ed4a34')
        loop.append(page)
    lengths=([70,60,70]*(n//3+1))[:n]
    lengths[-1]+=420
    loop[0].save(out/'ringside.gif',save_all=True,append_images=loop[1:],loop=0,disposal=2,duration=lengths)
if __name__=='__main__':save(*sys.argv[1:])
