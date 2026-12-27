"""Compact sampling sheets for the full motion viewer. One matched candidate at a time."""
from scripts.jim.preview import read,strip


def sheets(out):
    actor=read(out/'actor.json')
    sets={
        'ground':'JAB_1 JAB_2 FTILT FTILT_HIGH FTILT_LOW UTILT DTILT DASH_ATTACK FSMASH USMASH DSMASH GRAB',
        'air':'NAIR FAIR BAIR UAIR DAIR LANDING_NAIR LANDING_FAIR LANDING_BAIR LANDING_UAIR LANDING_DAIR',
        'feet':'IDLE WALK_SLOW WALK_MEDIUM WALK_FAST DASH RUN RUN_BRAKE RUN_TURN TURN CROUCH CROUCH_IDLE CROUCH_END',
        'leap':'JUMP_SQUAT JUMP_F JUMP_B AIR_JUMP_F AIR_JUMP_B FALL FALL_AERIAL LANDING_LIGHT LANDING_HEAVY FALL_SPECIAL LANDING_SPECIAL',
        'show':'MENU_WAIT MENU_SELECTED ENTRY_START ENTRY_END TAUNT MENU_VICTORY_1 MENU_VICTORY_2 MENU_LOSE',
        'special':'NSP_GROUND NSP_AIR DSP_GROUND DSP_AIR USP_GROUND USP_AIR GRAB_PULL THROW_F THROW_B'
    }
    assert {s for keys in sets.values() for s in keys.split()}==set(actor['clips'])-{'REST'}
    for title,keys in sets.items():
        clips={k:actor['clips'][k] for k in keys.split()}
        rows=[]
        for k,clip in clips.items():
            n=clip['n']-1
            pts=([1,5,8,12,17] if k.startswith('NSP') else [6,12,17,20,33] if k.startswith('DSP') else
                [3,9,13,22,37] if k.startswith('USP') else [round(u*n) for u in (.04,.23,.37,.59,.89)])
            rows.extend((0,k,t,-12 if k.startswith('MENU') else -90) for t in pts)
        strip([dict(actor,clips=clips,name='')],rows,out/(title+'.png'),columns=5,w=258 if title=='special' else 176,
              h=168,scale=.152)
