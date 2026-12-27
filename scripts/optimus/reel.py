"""Compare the first playable silhouette to the installed build with a 60 Hz scrubber."""
from preview import *
import os

def publish(out):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    before=data(OUT/'P01')
    actors=data(out)
    slots=read(out/'fighters/Optimus/animation_sources.json')
    plan=[('IDLE',24),('FOLD',36),('DRIVE',33),('RAM',28),('UNFOLD',18),
          ('IDLE',12),('AXE',40),('IDLE',14),('TAUNT',60),('IDLE',17)]
    def track(plan):
        return [(k,t%slots[k]['duration_ticks']) for k,d in plan for t in range(d)]
    all_slots=('MENU_WAIT MENU_SELECTED ENTRY_START ENTRY_END IDLE WALK_SLOW WALK_MEDIUM WALK_FAST '
        'DASH RUN RUN_TURN RUN_BRAKE TURN CROUCH CROUCH_IDLE CROUCH_END JUMP_SQUAT JUMP_F AIR_JUMP_F '
        'FALL LANDING_LIGHT JUMP_B AIR_JUMP_B FALL_AERIAL LANDING_HEAVY JAB_1 JAB_2 FTILT_HIGH FTILT FTILT_LOW '
        'UTILT DTILT DASH_ATTACK FSMASH USMASH DSMASH NAIR LANDING_NAIR FAIR LANDING_FAIR BAIR LANDING_BAIR '
        'UAIR LANDING_UAIR DAIR LANDING_DAIR GRAB GRAB_PULL THROW_F GRAB_PULL THROW_B AXE BOOST FALL_SPECIAL '
        'LANDING_SPECIAL FOLD DRIVE RAM UNFOLD TAUNT MENU_VICTORY_1 MENU_VICTORY_2 MENU_LOSE').split()
    assert set(all_slots)==set(slots)
    kit=track([(k,slots[k]['duration_ticks']*(2 if slots[k]['loop'] else 1)) for k in all_slots])
    short=track(plan)
    def row(s,t):
        return [s,t,form(s,t),s if s in before[0]['clips'] else 'IDLE']
    payload=dict(actors=actors+before[:1],width=432,height=400,scale=.37,ground=358,
                 sets={'Roll out':[row(*a) for a in short],'All 62 actions':[row(*a) for a in kit],
                       **{s:[row(s,t) for t in range(e['duration_ticks'])] for s,e in slots.items()}})
    html=(Path(__file__).parent/'screen.html').read_text(encoding='utf8')
    (out/'index.html').write_text(html.replace('/*raster*/',RASTER.read_text()).replace('/*payload*/',json.dumps(payload,separators=(',',':'))).replace('@VERSION',out.name),encoding='utf8')
    sheet(actors,out,[('IDLE',0,-90),('FOLD',6,-90),('FOLD',10,-90),('DRIVE',18,-90),('RAM',5,-90),
        ('UNFOLD',6,-90),('TAUNT',24,-90),('TAUNT',29,90),('TAUNT',18,-34),('AXE',17,-90),
        ('BOOST',11,-90),('MENU_VICTORY_1',40,-24)],'signature',4,242,254,.27)
    rows=[(k,t,-72 if k in ('IDLE','TAUNT','AXE') else -75) for k,t in short[::2]]
    pics=frames(actors,rows,354,306,.298,285)
    pics=[pic.convert('RGB').quantize(128) for pic in pics]
    pics[0].save(out/'roll-out.gif',save_all=True,append_images=pics[1:],loop=0,
             duration=[10*(round((i+1)*10/3)-round(i*10/3)) for i in range(len(pics))],optimize=False)
    for group,i in enumerate(range(0,len(all_slots),10)):
        rows=[]
        for k in all_slots[i:i+10]:
            n=slots[k]['duration_ticks']
            rows.extend((k,round(t*n/7),-22 if k.startswith('MENU') else -90) for t in range(8))
        sheet(actors,out,rows,'study'+str(group),8,147,145,.143)
    print(out,len(slots),'actions',len(kit),'review ticks',flush=True)
if __name__=='__main__':publish(OUT/sys.argv[1])
