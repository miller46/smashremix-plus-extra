"""Make a local, dependency-free model viewer and an animated sampler from native game data."""
import base64,io
from inspect_motion import inspect
from review import *
from acting import SLOTS,AIRS,STRIKES

def study(out,pair):
    samples={k:base64.b64encode((out/(f+'.wav')).read_bytes()).decode() for k,f in [('voice','call'),('slam','book')]}
    slot_order=['DSMASH','JUMP_F','FALL','AIR_JUMP_F','FALL_AERIAL','IDLE','NSP_GROUND','USP_GROUND','FALL_SPECIAL','LANDING_SPECIAL','DSP_GROUND',
          'NSP_AIR','USP_AIR','DSP_AIR','TAUNT','MENU_SELECTED']
    source=read(out/'Mises/export-manifest.json')
    if 'suits' in source['model']:
        preview_suits(out,pair,source['model'])
    clips={k:source['clips'][k]['ticks'] for k in dict.fromkeys(slot_order+list(source['clips']))}
    for k,n in clips.items():assert k+str(n) in pair[1]['frames'],(k,n)
    page=(HERE/'study.html').read_text(encoding='utf8').replace('@VERSION',out.name).replace('@DRAW',DRAW.read_text(encoding='utf8'))
    clocks={k:val['ticks'] for k,val in read(previous()/'export-manifest.json')['clips'].items()}
    page=page.replace('@OLD_CLOCKS',json.dumps(clocks)).replace('@OLD','L5' if 'RUN0' in pair[0]['frames'] else 'R48')
    for k,x in [('PAIR',pair),('CLIPS',clips),('SAMPLES',samples)]:page=page.replace('@'+k,json.dumps(x,separators=(',',':')))
    (out/'index.html').write_text(page,encoding='utf8')
    # Check every selection and every frame endpoint through the very JS the file ships with.
    js=page.split('<script>')[1].split('</script>')[0]
    mock="""const cells={},document={getElementById:id=>cells[id]??={add:()=>{},setAttribute:()=>{},
    getContext:()=>({putImageData:()=>{},fillRect:()=>{}}),value:1}},requestAnimationFrame=()=>{};
    class Option{};class ImageData{constructor(x){if(!x.some(v=>v))throw Error("empty render")}}
    """
    test="""running=false; for(let j=0;j<keys.length;j++){
    select(j);tick(100);cursor=clips[keys[j]];tick(101);step(-1);tick(102)}console.log(keys.length,'clips tested')"""
    subprocess.run(['node','--v8-pool-size=1'],input=(mock+js+test).encode(),check=True)
    return clips

def preview_suits(out,pair,model):
    data=(out/'Mises/character.bin').read_bytes()
    actors=[]
    board=Image.new('RGB',(980,320),'#243b49')
    d=ImageDraw.Draw(board)
    canonical=pair[1]
    for i,(name,displays) in enumerate(model['suits'].items()):
        colors={}
        for j,addr in displays.items():
            original=display_triangles(data,model['display_offsets'][j])
            alternate=display_triangles(data,addr)
            assert len(original)==len(alternate)
            for t,u in zip(original,alternate):
                for (v,rgb),(w,color) in zip(t,u):
                    assert v==w
                    a=bytes(rgb[:3]).hex();b=bytes(color[:3]).hex()
                    assert colors.setdefault(a,b)==b
        faces=[]
        for *ix,c in canonical['f']:
            j=str(canonical['v'][ix[0]][0])
            faces.append([*ix,colors.get(c,c) if j in displays else c])
        actors.append(dict(canonical,f=faces))
        label(d,i*245+20,15,name,19,'#ffdf9b','cambriab.ttf')
    for i,img in enumerate(render(actors,[view('IDLE0',-26,i,245,272,264,.36,-4) for i in range(4)])):
        board.paste(img,(i*245,46),img)
    board.save(out/'jackets.png')

def reel(out,pair):
    keys=[('MENU_SELECTED','Class is in session',-15),('IDLE','One small objection',-69),('NSP_GROUND','Compound Interest',-80),
          ('USP_GROUND','Inflation',-76),('FALL_SPECIAL','Inflation',-76),('LANDING_SPECIAL','Inflation',-76),
          ('DSP_GROUND','Market Correction',-70),('FSMASH','The hardback edition',-60),('TAUNT','Please see page 813',-72),
          ('MENU_LOSE','Demand a recount',-17)]
    frames=[]
    for k,tag,angle in keys:
        n=SLOTS[k][0]
        views=[view(k+str(t),angle,1,374,324,300,.32,-35) for t in range(0,n,2)]
        for img in render(pair,views,1):
            card=Image.new('RGB',(386,396),'#162938')
            d=ImageDraw.Draw(card)
            d.rectangle((6,6,379,389),outline='#977c4e')
            d.line((26,313,360,313),fill='#536062')
            label(d,23,18,'LUDWIG VON MISES    /    '+out.name,13)
            card.paste(img,(6,13),img)
            label(d,23,336,tag,26,'#fff1cc','cambriab.ttf')
            frames.append(card)
    frames[0].save(out/'seminar.gif',save_all=True,append_images=frames[1:],loop=0,duration=[30,30,40]*(len(frames)//3+1),optimize=True)

def seams(out):
    pkg=out/'Mises'
    data=read(pkg/'export-manifest.json')
    mats={k:motion(pkg,k) for k in data['clips']}
    pairs=[(k,k) for k in mats if data['clips'][k]['loop']]
    for path in ['IDLE CROUCH CROUCH_IDLE CROUCH_END IDLE DASH RUN RUN_BRAKE IDLE',
                 'MENU_WAIT MENU_SELECTED MENU_WAIT','ENTRY_START ENTRY_END IDLE',
                 'IDLE TURN IDLE','RUN RUN_TURN RUN','IDLE JUMP_SQUAT JUMP_F FALL AIR_JUMP_F FALL_AERIAL',
                 'JUMP_SQUAT JUMP_B FALL AIR_JUMP_B FALL_AERIAL',
                 'IDLE USP_GROUND FALL_SPECIAL','FALL USP_AIR FALL_SPECIAL',
                 'GRAB_PULL THROW_F IDLE','GRAB_PULL THROW_B IDLE','LANDING_SPECIAL IDLE',
                 'LANDING_HEAVY IDLE','LANDING_LIGHT IDLE','IDLE TAUNT IDLE',
                 'IDLE DSP_GROUND IDLE NSP_GROUND IDLE','FALL DSP_AIR FALL NSP_AIR FALL',
                 'IDLE GRAB IDLE','RUN DASH_ATTACK IDLE','CROUCH_IDLE DTILT IDLE',
                 *['IDLE '+k+' IDLE' for k in STRIKES if k not in (*AIRS,'DASH_ATTACK','DTILT')],
                 *['FALL '+k+' FALL' for k in AIRS],*['LANDING_'+k+' IDLE' for k in AIRS]]:
        pairs.extend(zip(path.split(),path.split()[1:]))
    results={}
    for a,b in pairs:
        last=mats[a][-1]
        if a in ('TURN','RUN_TURN'):last=np.diag([-1.,1.,-1.])@last
        delta=np.linalg.norm((last-mats[b][0])[:,:,3],axis=1)
        results[a+' / '+b]=round(float(max(delta)),3)
    write(out/'seams.json',results)
    print(len(results),'joins',sorted(results.items(),key=lambda x:-x[1])[:5])
    assert max(results.values())<2
    v=np.array(mesh(pkg)['v'])
    coords=np.c_[v[:,1:],np.ones(len(v))]
    checks={}
    for k,m in mats.items():
        p=np.einsum('tnij,nj->tni',m[:,v[:,0]],coords)
        assert np.isfinite(p).all()
        floor=p[:,:,1].min(1)
        steps=np.linalg.norm(np.diff(p,axis=0),axis=2).max(1)
        checks[k]=dict(low=round(float(floor.min()),2),lift=round(float(floor.max()),2),step=round(float(steps.max()),2),when=int(steps.argmax()))
    write(out/'bounds.json',checks)
    print('Lowest',sorted(checks.items(),key=lambda kv:kv[1]['low'])[:4])
    print('Fastest',sorted(checks.items(),key=lambda kv:-kv[1]['step'])[:4])
if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    out=HOME/sys.argv[1]
    pair=inspect(out)
    study(out,pair)
    reel(out,pair)
    seams(out)
    if (out/'contacts.json').exists():
        from scripts.mises.seminar.polish import proof
        proof(out,pair)
