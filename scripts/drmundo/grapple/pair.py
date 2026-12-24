"""Reconstruct the partner's captured and thrown pose about the measured grip.
Native traces, when available, supply the actual matrix and attachment point.
"""
from clinic import *
import numpy as np,subprocess,math
from PIL import Image,ImageDraw
d=dest()
a=read(d/'actor.json')
g=read(d/'geometry.json')
mirror=read((d if (d/'partner.json').exists() else OUT/'baseline')/'partner.json')['frames']
blue=[]
for tex in a['tex']:
    rgba=np.array(tex).reshape(-1,4)
    r,g2,b=rgba[:,:3].T.copy()
    purple=(b>g2*1.14)&(b>r*.96)
    rgba[purple,0]=g2[purple]*.89
    rgba[purple,1]=b[purple]*.97
    rgba[purple,2]=r[purple]*.65
    blue.append(rgba.reshape(-1).tolist())
n=len(a['v']);offset=len(a['tex'])
pairs=[[i+26,*v] for i,*v in a['v']]
a['tex']+=blue
a['tris'] += [[i+n,j+n,k+n,col+offset,uv,colors,blade] for i,j,k,col,uv,colors,blade in a['tris']]
a['v']+=pairs
a['marks'].update(GRAB_HOLD=dict(END=60))
for k in ('oldIDLE','newIDLE'):
    a['motion'][k]=a['motion'][k][:22]
a['grip']={}
for prefix in ('old','new'):
    traces=read(d/'path.json') if prefix=='new' and (d/'path.json').exists() else {}
    for slot in (*SLOTS,'GRAB_HOLD','IDLE'):
        key=prefix+slot
        a['grip'][key]=g[prefix][slot]['palm'] if slot!='IDLE' else [[0,0,0]]*22
        for t,frame in enumerate(a['motion'][key]):
            palm=np.array(a['grip'][key][t])
            rot=np.eye(3)
            if slot in ('GRAB','IDLE'):
                idle=np.asarray(a['motion'][prefix+'IDLE'][t%22][:25])
                other=np.diag([-1.,1.,-1.])@idle
                other[:,:,3]+=np.array([0,0,415])
            else:
                throw=slot.startswith('THROW')
                release=GRABS[slot]['release'] if throw else 18
                k=min(release,t) if slot!='GRAB_HOLD' else 18
                pose=np.array(mirror['THROWN' if throw else 'PULL'][k])
                if throw:
                    rot=np.asarray(a['motion'][key][k][25])[:,:3]/1.05
                    anchor=np.array(a['grip'][key][k])
                else:anchor=np.array([palm[0],pose[1,1,3]*1.05,palm[2]])
                if slot in traces:
                    point=traces[slot][min(t,len(traces[slot])-1) if slot=='GRAB_HOLD' else k]
                    anchor=np.array(point['center'])
                    rot=np.array(point['basis'])
                # Only the arc after separation is a drawing aid.
                f=max(0,t-release) if throw else 0
                angle=math.radians(GRABS[slot]['angle']) if throw else 0
                anchor+=np.array([0,math.sin(angle)*81*f-1.4*f*f,(1 if slot=='THROW_F' else -1)*math.cos(angle)*81*f])
                pose[:,:,3]-=pose[1,:,3].copy()
                other=(rot@pose)*1.05
                other[:,:,3]+=anchor
            frame.extend(other.round(5).tolist())
savefile=d/'duet.json'
payload=json.dumps(a,separators=(',',':'))
savefile.write_text(payload)
times=dict(GRAB_PULL=[0,5,11,18],GRAB_HOLD=[5,20,28,36],THROW_F=[0,7,13,17,19,20,22,25],THROW_B=[7,12,16,18,19,20,22,25])
for name,angle in [('pair',-84),('facing',84),('turn',-42)]:
    if name!='pair' and 'all' not in sys.argv:continue
    w,h=188,157
    views=[dict(slot=s,t=t,W=w,H=h,angle=angle,scale=.091,center=(-170 if angle<0 else 170) if s=='THROW_B' and t>=20 else (175 if angle<0 else -175),ground=146) for s,row in times.items() for t in row]
    raw=subprocess.run(['node','--v8-pool-size=1',str(HERE.parent/'specials/draw.js')],input=('['+payload+','+json.dumps(views)+']').encode(),stdout=subprocess.PIPE,check=True).stdout
    step=w*h*4
    im=Image.new('RGB',(w*8,3*h),'#201e2d')
    pen=ImageDraw.Draw(im)
    for i,v in enumerate(views):
        x=i%8*w;y=i//8*h
        shot=Image.frombytes('RGBA',(w,h),raw[i*step:(i+1)*step])
        pen.line((x,y+146,x+w,y+146),fill='#595374')
        im.paste(shot,(x,y),shot)
        pen.text((x+3,y+3),v['slot']+' '+str(v['t']),fill='#c5ff8f')
    im.save(d/(name+'.png'))
