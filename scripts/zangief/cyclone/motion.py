"""Audit continuity at the sampled endpoints of the delivered animation streams."""
if __package__:from .review import *
else:from review import *
def run(v):
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    out=D/v;pkg=out/'Zangief'
    manifest=read(pkg/'animation_sources.json')
    table={};ends={};joins={}
    for name,m in manifest.items():
        w=frames(pkg,name);points=w[:,:25,:,3]
        assert np.isfinite(w).all() and len(w)==m['duration_ticks']+1
        delta=np.linalg.norm(np.diff(points,axis=0),axis=-1)
        seam=np.linalg.norm(points[-1]-points[0],axis=-1)
        i,j=np.unravel_index(np.argmax(delta),delta.shape)
        table[name]=dict(ticks=len(w)-1,loop=m['loop'],seam=float(np.max(seam)),fastest_tick=int(i+1),
                         joint=int(j+4),fastest_units=float(delta[i,j]))
        # A forearm can spin in place without moving a tracked joint.
        # Compare actual orientations as well as the joint paths.
        r=w[:,:25,:,:3]
        trace=np.einsum('tijk,tijk->ti',r[1:],r[:-1])
        angle=np.degrees(np.arccos(np.clip((trace-1)*.5,-1,1)))
        x,y=np.unravel_index(np.argmax(angle),angle.shape)
        table[name].update(angular_tick=int(x+1),angular_joint=int(y+4),degrees=float(angle[x,y]))
        ends[name]=(points[0],points[-1])
    for a,b in [('SPD_HOLD','SPD_RECOVERY'),('GRAB_PULL','THROW_F'),('GRAB_PULL','THROW_B'),
                ('SKY_GROUND','FALL_SPECIAL'),('SKY_AIR','FALL_SPECIAL'),('ENTRY_START','ENTRY_END'),
                ('ENTRY_END','IDLE'),('CROUCH','CROUCH_IDLE'),('CROUCH_IDLE','CROUCH_END'),
                ('DASH','RUN'),('MENU_WAIT','MENU_SELECTED'),('MENU_SELECTED','MENU_WAIT')]:
        joins[a+' to '+b]=float(np.max(np.linalg.norm(ends[a][1]-ends[b][0],axis=-1)))
    print('Tracks',len(table),'ticks',sum(e['ticks'] for e in table.values()))
    print('Worst loop',max((round(e['seam'],2),k) for k,e in table.items() if e['loop']))
    print('Biggest turns',sorted([(round(m['degrees']),k,m['angular_joint'],m['angular_tick']) for k,m in table.items()],reverse=True)[:18])
    print('Joins',[(k,round(d,2)) for k,d in joins.items()])
    (out/'motion-review.json').write_text(json.dumps(dict(slots=table,joins=joins),indent=2))
if __name__=='__main__':run(sys.argv[1])
