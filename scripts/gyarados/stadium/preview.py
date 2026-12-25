"""Single-file offline filmstrip and motion player using the native motion streams."""
from review import *
from combat import times
def preview(folder):
    rows=read(PKG/'animation_sources.json')['bindings']
    clips={s:decode(s,r) for s,r in rows.items()}
    parts=actor(clips=clips)
    size_multi=read(folder/'size.json')['GYARADOS']['scale']
    parts['mesh']['scale']=size_multi
    spells=['RAGE_GROUND','RAGE_AIR','BEAM_GROUND','BEAM_AIR','USP_GROUND','USP_AIR','FALL_SPECIAL','LANDING_SPECIAL']
    menus=['MENU_SELECTED','TAUNT','MENU_VICTORY_1','MENU_VICTORY_2','MENU_LOSE','ENTRANCE_ARRIVE','ENTRANCE_SETTLE']
    air=[s for s in rows if s[-4:] in ('NAIR','FAIR','BAIR','UAIR','DAIR')]
    ground=[s for s in rows if 'TILT' in s or 'SMASH' in s or 'JAB' in s or s=='DASH_ATTACK']
    grabs=['GRAB','GRAB_PULL','THROW_F','THROW_B']
    groups={'Specials':spells,'Ground attacks':ground,'Air and landing':sorted(air,key=lambda s:(s[-4:],len(s))),
            'Grabs':grabs,'Acting':menus}
    remaining=set(rows).difference(sum(groups.values(),[]))
    groups['Movement']=['IDLE']+sorted(remaining-{'IDLE'})
    assert sorted(sum(groups.values(),[]))==sorted(rows)
    tip_local=np.r_[(tip-xyz[8])@R[8],1]
    muzzles={s:(clips[s][14,8]@tip_local*size_multi).tolist() for s in spells[:2]}
    actors=[parts]
    write(folder/'actor.json',parts)
    power={k:[a,b,c+(2 if k.startswith('JAB') else 6 if 'SMASH' in k else 4),d] for k,(a,b,c,d) in times.items()}
    # In-place review order. No simulated stage movement or crossfading.
    sequence='''MENU_SELECTED ENTRANCE_ARRIVE ENTRANCE_SETTLE IDLE WALK_SLOW WALK_MEDIUM WALK_FAST TURN
    DASH RUN RUN RUN_TURN RUN RUN_BRAKE CROUCH CROUCH_IDLE CROUCH_END JUMP_SQUAT JUMP_F AIR_JUMP_F
    AIR_JUMP_F AIR_JUMP_B FALL_AERIAL LANDING_LIGHT JUMP_B FALL LANDING_HEAVY JAB_1 JAB_2'''.split()
    sequence+=[s for s in ground if s not in sequence]
    for s in ('NAIR','FAIR','BAIR','UAIR','DAIR'):
        sequence.extend([s,'LANDING_'+s])
    sequence+='''GRAB GRAB_PULL THROW_F GRAB GRAB_PULL THROW_B RAGE_GROUND RAGE_AIR BEAM_AIR BEAM_GROUND
    USP_GROUND LANDING_SPECIAL USP_AIR FALL_SPECIAL LANDING_SPECIAL TAUNT MENU_VICTORY_1 MENU_VICTORY_2
    MENU_LOSE MENU_SELECTED'''.split()
    assert set(sequence)==set(rows)
    pulses={s:{t:(clips[s][t,8]@tip_local*size_multi).tolist() for t in (14,20,26)} for s in spells[:2]}
    cfg=dict(mario=read(folder/'roster.json')['MARIO']['frames'][0],pulses=pulses,sequence=sequence,width=840,height=432,ground=302,scale=.143,actors=actors,groups=groups,
             hitboxes=read(folder/'contact.json')['routes'],origins=muzzles,spell=read(OUT/'spell.json'),timing=power)
    # Keep the model and projection in the same coordinate system.
    rasterjs=js.read_text().split("if(typeof process")[0].replace('W/2+scale*','p.center+scale*')
    html=(Path(__file__).with_name('preview.html')).read_text(encoding='utf-8')
    page=html.replace('/*STUDY*/',rasterjs).replace('/*DATA*/',json.dumps(cfg,separators=(',',':'))).replace('VERSION',folder.name)
    (folder/'index.html').write_text(page,encoding='utf-8')
    # Inspect the start and finish as well as the decisive frames in each group.
    for k,slots in groups.items():
        frames=[];labels=[]
        for s in slots:
            n=rows[s]['duration']
            key=s.split('_')[0] if s.startswith(('FTILT','FSMASH')) else s
            a,b=times.get(key,(int(.3*n),int(.59*n)))[:2]
            if s in spells[:2]:a,b=14,18
            if s.startswith('BEAM_'):a,b=27,38
            if s=='DSMASH':b=33
            for t in (0,a//2,a,(a+b)//2,b,(b+n)//2,n):
                frames.append((0,s,t,-23 if s.startswith('MENU_') else -90))
                labels.append(s.replace('MENU_','')+' '+str(t))
        size,scale,floor=(182,.106,.82) if k=='Specials' else (132,.079,.82)
        if k in ('Specials','Air and landing'):
            size,scale,floor=176,.094,.68
        if k=='Specials':
            size,scale,floor=222,.089,.561
        width=304 if k=='Air and landing' else 246 if k=='Specials' else 204
        tiles=raster([parts],frames,width,scale/size_multi,floor*size/width)
        sheet([im.crop((0,0,width,size)) for im in tiles],7,folder/(k.split()[0]+'.png'),labels)
    print('Preview',folder,len(rows),'clips and six sheets')
if __name__=='__main__':
    lease();preview(OUT/sys.argv[1])
