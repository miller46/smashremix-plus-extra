"""L5 comparisons in the same orthographic camera, using each version's packed clock."""
from review import *
from acting import SLOTS,AIRS,ANGLES

def sequence(out,pair):
    if 'RUN0' not in pair[0]['frames']:return
    scenes=[('The low sweep',['DSMASH','DSMASH']),
            ('Jump and fall',['JUMP_F','FALL','FALL','LANDING_LIGHT']),
            ('Second jump',['AIR_JUMP_B','FALL_AERIAL','LANDING_HEAVY']),
            ('Up B and helpless fall',['USP_GROUND','FALL_SPECIAL','FALL_SPECIAL','LANDING_SPECIAL']),
            ('Book strikes',['JAB_1','JAB_2','FSMASH','USMASH']),
            ('In the air',['FAIR','LANDING_FAIR','BAIR','LANDING_BAIR','DAIR','LANDING_DAIR']),
            ('Compound Interest',['NSP_GROUND','DSP_GROUND'])]
    w,h=284,261
    frames=[]
    old=read(previous()/'export-manifest.json')['clips']
    for title,keys in scenes:
        samples=[]
        elapsed=0
        for j,k in enumerate(keys):
            n,loop=SLOTS[k]
            if not loop or j==0 or keys[j-1]!=k:elapsed=0
            samples.extend((k,t,(t+elapsed)%old[k]['ticks']) for t in range(n))
            elapsed+=n
        views=[view(k+str(prev if i==0 else t),-82,i,w,h,243,.25,-26)
               for k,t,prev in samples[::2] for i in (0,1)]
        images=render(pair,views,1)
        for a,(k,t,prev) in enumerate(samples[::2]):
            card=Image.new('RGB',(w*2,340),'#142637')
            d=ImageDraw.Draw(card)
            label(d,16,10,title,23,'#ffe7b2','cambriab.ttf')
            label(d,350,17,'LUDWIG VON MISES',12,'#adbdb8')
            for i,name in enumerate(['L5',out.name]):
                xx=i*w
                d.rectangle((xx+2,47,xx+w-3,306),fill=['#24384b','#20464d'][i])
                d.line((xx+4,290,xx+w-5,290),fill='#64878b')
                label(d,xx+13,56,name,16)
                im=next(images)
                card.paste(im,(xx,47),im)
            label(d,15,314,k.replace('_',' ')+'    /    '+str(t),12)
            d.line((258,322,258+int(285*(a+1)/len(samples[::2])),322),fill='#dfa850',width=3)
            frames.append(card)
    frames[0].save(out/'polish.gif',save_all=True,append_images=frames[1:],loop=0,
                   duration=[30,30,40]*(len(frames)//3+1),optimize=True)
    print('Compared against L5 at game speed',len(frames),'frames')

def panel(out,pair):
    if 'RUN0' not in pair[0]['frames']:return
    cases=[('DSMASH',[5,9,11,16,21,23,30]),('FALL',[0,4,8,12,16,20,24]),
           ('FALL_SPECIAL',[0,4,8,12,16,20,24])]
    w,h=167,146
    board=Image.new('RGB',(w*7,(h*2+30)*3),'#142637')
    d=ImageDraw.Draw(board)
    views=[]
    for j,(k,samples) in enumerate(cases):
        base=j*(h*2+30)
        label(d,12,base+4,{'DSMASH':'Down smash','FALL':'After jump','FALL_SPECIAL':'After Up B'}[k],17)
        for i in range(2):
            y=base+30+h*i
            d.rectangle((0,y,w*7,y+h-1),fill=['#24384b','#20464d'][i])
            label(d,11,y+5,['L5',out.name][i],13,'#fff1cf')
            d.line((0,y+h-9,7*w,y+h-9),fill='#537581')
            for t in samples:views.append(view(k+str(t),-85,i,w,h,h-9,.142,-12))
    for j,im in enumerate(render(pair,views,2)):
        board.paste(im,(j%7*w,30+(j//14)*(h*2+30)+h*(j//7%2)),im)
    board.save(out/'changes.png')

def contact(out):
    pkg=out/'Mises'
    script=read(out/'contacts.json')['DSMASH']
    mats=motion(pkg,'DSMASH')
    records=[]
    assert len(script)==2
    for direction,window in zip((1,-1),script):
        box=window['boxes'][0]
        assert box['joint']==10
        samples=mats[window['first']:window['stop'],6]@np.array(box['center']+[1])
        depths=samples[:,0]
        assert depths.min()<0<depths.max()
        assert np.min(direction*samples[:,2])>220 and samples[:,1].max()<194,samples
        records.append(dict(direction=direction,centers=samples.round(1).tolist(),radius=box['radius']))
    write(out/'sweep.json',records)
    print('Low sweep, both sides crossed the match plane')

def displacement(out,pair):
    if 'RUN0' not in pair[0]['frames']:return
    # Anchor sites on wrist and feet. Report projected travel per cycle,
    # plus the last third of each ascent before a fall can even be selected.
    report={}
    for k in ('JUMP_F','JUMP_B','AIR_JUMP_F','AIR_JUMP_B','USP_GROUND','USP_AIR',
              'FALL','FALL_AERIAL','FALL_SPECIAL'):
        row={}
        for i,actor in enumerate(pair):
            n=0
            while k+str(n+1) in actor['frames']:n+=1
            start=0 if k.startswith('FALL') else (2*n)//3
            joints=np.array([actor['frames'][k+str(t)] for t in range(start,n+1)])
            screen=joints[:,[6,12,19,24]][:,:,1:,3]
            assert screen.shape==(n-start+1,4,2)
            travel=np.ptp(screen,axis=0)
            row[('L5',out.name)[i]]=dict(first=start,last=n,vertical_and_forward_range=
                dict(zip(('book','finger','left_shoe','right_shoe'),travel.round(1).tolist())))
        report[k]=row
    write(out/'movement.json',report)

def tour(out,pair):
    """Play each authored action at 60 ticks/s, with a second cycle on the loops."""
    paths={
        'Footwork':'IDLE WALK_SLOW WALK_MEDIUM WALK_FAST DASH RUN RUN_TURN RUN RUN_BRAKE TURN CROUCH CROUCH_IDLE CROUCH_END',
        'Flight':'JUMP_SQUAT JUMP_F FALL LANDING_LIGHT JUMP_SQUAT JUMP_B FALL AIR_JUMP_F FALL_AERIAL AIR_JUMP_B FALL_AERIAL LANDING_HEAVY',
        'Floor':'JAB_1 JAB_2 DASH_ATTACK UTILT DTILT FTILT FSMASH USMASH DSMASH',
        'Angles':' '.join(k+a for k in ('FTILT','FSMASH') for a in ANGLES if a),
        'Airwork':' '.join(k+' LANDING_'+k for k in AIRS),
        'Specials':'NSP_GROUND NSP_AIR USP_GROUND FALL_SPECIAL LANDING_SPECIAL USP_AIR FALL_SPECIAL LANDING_SPECIAL DSP_GROUND DSP_AIR',
        'Throws':'GRAB GRAB_PULL THROW_F GRAB_PULL THROW_B TAUNT',
        'Curtain':'MENU_WAIT MENU_SELECTED ENTRY_START ENTRY_END MENU_VICTORY_1 MENU_VICTORY_2 MENU_VICTORY_3 MENU_LOSE'}
    done=set()
    w,h=224,210
    for title,path in paths.items():
        keys=path.split()
        done.update(keys)
        seq=[(k,t) for k in keys for n,loop in [SLOTS[k]] for cycle in range(1+int(loop)) for t in range(n)]
        views=[view(k+str(t),-82,1,w,h,h-8,.206,0) for k,t in seq[::2]]
        frames=[]
        for (k,t),im in zip(seq[::2],render(pair,views,1),strict=True):
            card=Image.new('RGB',(w,h+22),'#203947')
            d=ImageDraw.Draw(card)
            d.line((0,h-8,w,h-8),fill='#527488')
            card.paste(im,(0,0),im)
            label(d,8,h+1,k.replace('_',' '),12)
            label(d,w-32,h+1,str(t),12,'#c9daca')
            frames.append(card)
        frames[0].save(out/(title+'-motion.gif'),save_all=True,append_images=frames[1:],loop=0,
                       duration=[30,30,40]*(len(frames)//3+1),optimize=True)
    assert done==set(SLOTS),set(SLOTS)-done
    print('Tour rendered',len(done),'clips in',len(paths),'groups')

def proof(out,pair):
    displacement(out,pair)
    panel(out,pair)
    sequence(out,pair)
    contact(out)
    tour(out,pair)

if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    out=HOME/sys.argv[1]
    proof(out,actors(out/'Mises'))
