from review import *
from acting import back
lease()
folder=OUT/sys.argv[1]
g=read(folder/'actor.json')
old=read(OUT/'G4/actor.json')
poses=g['clips']['IDLE']
w=np.frombuffer(base64.b64decode(poses['world']),'<f4').reshape(-1,25,3,4)
g['clips']={'IDLE':poses}
ticks=(0,15,29,42,68,103)
old['clips']={'IDLE':old['clips']['IDLE']}
pics=raster([old,g],[(k,'IDLE',i,-90) for i in ticks for k in (0,1)],1130,.32,.86)
sheet([pic.crop((0,510,525,980)) for pic in pics],4,folder/'tail.png',[f'{v}    /    {t}' for t in ticks for v in ('G4',folder.name)])
# Play the entire idle loop at 20 fps with a fixed crop on the rear arch.
js_tail=folder/'tail.cjs'
js_tail.write_text(js.read_text().replace('W/2+scale*','p.center+scale*'))
cfg=dict(width=496,height=352,scale=.208,center=493,ground=321,actors=[old,g])
tiles=[]
font=ImageFont.truetype('segoeuib.ttf',16)
for start in range(0,len(w)-1,36):
    ticks=[(k,'IDLE',t,-90) for t in range(start,min(start+36,len(w)-1),3) for k in (0,1)]
    raw=subprocess.check_output(['node',js_tail],input=(json.dumps(cfg)+'\n'+json.dumps(ticks)).encode())
    for i,pair in enumerate(np.frombuffer(raw,np.uint8).reshape(-1,2,352,496,4)):
        im=Image.fromarray(np.concatenate(pair,axis=1)[:,:,:3])
        draw=ImageDraw.Draw(im)
        for j,title in enumerate(('G4',folder.name)):
            draw.text((496*j+15,12),f'{title}    /    Idle     {ticks[i*2][2]:03}',font=font,fill='#85edff' if j else '#bbc9db')
        tiles.append(im)
tiles[0].save(folder/'tail.gif',save_all=True,append_images=tiles[1:],duration=50,loop=0,disposal=1)
assert np.allclose(xyz[back[1:]],src[[38,39,40,41,43,44,46,47,48]])
assert np.array_equal(w[0],w[-1])
# Compare the exported joint motion to the fitted source and verify
# every adjacent ring over a full idle cycle, including the branch handoff.
result={}
for a,b in zip(back,back[1:]):
 d=w[:,a,:,:3]@R[a].T@(xyz[b]-xyz[a])+w[:,a,:,3]-w[:,b,:,3]
 gap=np.linalg.norm(d,axis=1)
 print(a,b,round(gap.max(),1),np.argmax(gap))

 result[str(b)]=float(gap.max())
 assert gap.max()<(21 if b<=16 else 10)
 assert np.linalg.det(w[:,b,:,:3]).min()>.985
 assert np.linalg.norm(w[:,b,:,3]-w[:,a,:,3],axis=1).min()>55
write(folder/'tail.json',dict(sha256=read(folder/'build.json')['sha256'],frames=len(w),peak_joint_error=result))
