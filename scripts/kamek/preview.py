"""Single-file offline filmstrip and motion player using the native motion streams."""
from review import *
from combat import times
def preview(folder):
    rows=read(PKG/'animation_sources.json')['bindings']
    clips={s:decode(s,r) for s,r in rows.items()}
    parts=actor(clips=clips)
    spells=['GLYPH_GROUND','GLYPH_AIR','HEX_GROUND','HEX_AIR','USP_GROUND','USP_AIR','FALL_SPECIAL','LANDING_SPECIAL']
    menus=['MENU_SELECTED','TAUNT','MENU_VICTORY_1','MENU_VICTORY_2','MENU_LOSE','ENTRANCE_ARRIVE','ENTRANCE_SETTLE']
    air=[s for s in rows if s[-4:] in ('NAIR','FAIR','BAIR','UAIR','DAIR')]
    ground=[s for s in rows if 'TILT' in s or 'SMASH' in s or 'JAB' in s or s=='DASH_ATTACK']
    grabs=['GRAB','GRAB_PULL','THROW_F','THROW_B']
    groups={'Magic':spells,'Ground attacks':ground,'Air and landing':sorted(air,key=lambda s:(s[-4:],len(s))),
            'Grabs':grabs,'Acting':menus}
    remaining=set(rows).difference(sum(groups.values(),[]))
    groups['Movement']=['IDLE']+sorted(remaining-{'IDLE'})
    assert sorted(sum(groups.values(),[]))==sorted(rows)
    tip_local=np.r_[(tip-xyz[12])@R[12],1]
    muzzles={s:(clips[s][14,12]@tip_local).tolist() for s in spells[:2]}
    actors=[parts]
    if (OUT/'K6/index.html').is_file() and folder.name!='K6':
        from compare import previous
        actors.append(previous())
    cfg=dict(width=840,height=432,ground=316,scale=.405,actors=actors,groups=groups,
             origins=muzzles,spell=read(OUT/'spell.json'),timing=times)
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
            if s=='DSMASH':b=33
            for t in (0,a//2,a,(a+b)//2,b,(b+n)//2,n):
                frames.append((0,s,t,-23 if s.startswith('MENU_') else -90))
                labels.append(s.replace('MENU_','')+' '+str(t))
        size,scale,floor=(190,.15,.73) if k=='Magic' else (146,.148,.84)
        sheet(raster([parts],frames,size,scale,floor),7,folder/(k.split()[0]+'.png'),labels)
    print('Preview',folder,len(rows),'clips and six sheets')
if __name__=='__main__':
    lease();preview(OUT/sys.argv[1])
