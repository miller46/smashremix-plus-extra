"""At contact and after it, inspect the pose from both sides at the same scale."""
from review import *
from acting import SLOTS,STRIKES
def sheet(out,pair,title,rows,sc=.216):
    w,h=229,194
    canvas=Image.new('RGB',(w*5,len(rows)*h+48),'#17283a')
    d=ImageDraw.Draw(canvas);label(d,21,7,title,25,'#ffdf9b','cambriab.ttf')
    views=[]
    for i,(k,ts) in enumerate(rows):
        for j,t in enumerate(ts):
            x=w*j;y=48+i*h
            d.rectangle((x+1,y+1,x+w-1,y+h-1),fill='#203345' if i%2 else '#243b49')
            d.line((x,y+h-9,x+w,y+h-9),fill='#56737c')
            label(d,x+7,y+2,(k+'  ' if not j else '')+str(t),12)
            views.append(view(k+str(t),-81 if j<4 else 79,1,w,h,h-9,sc,(-37 if j<4 else 37)))
    for i,img in enumerate(render(pair,views,1)):canvas.paste(img,(w*(i%5),48+h*(i//5)),img)
    canvas.save(out/(title.split(' ')[0]+'.png'))
def inspect(out):
    pkg=out/'Mises'
    pair=actors(pkg)
    compare(out,pair)
    sheet(out,pair,'Seminar   /   specials',[('NSP_GROUND',[0,6,14,26,26]),('NSP_AIR',[3,10,17,22,30]),('USP_GROUND',[5,9,16,27,16]),('FALL_SPECIAL',[0,10,22,30,24]),('DSP_GROUND',[7,11,15,26,16]),('DSP_AIR',[1,7,15,23,17])],.19)
    sheet(out,pair,'Steps   /   walk, run and turn',[(k,[0,n//4,n//2,3*n//4,n//4]) for k in ['WALK_FAST','DASH','RUN','RUN_TURN','JUMP_F','AIR_JUMP_B','FALL','CROUCH'] for n,_ in [SLOTS[k]]])
    if 'NAIR0' in pair[1]['frames']:
        for title,slots in [('Ground',['JAB_1','JAB_2','DASH_ATTACK','FTILT','UTILT','DTILT','FSMASH','USMASH','DSMASH']),('Air',['NAIR','FAIR','BAIR','UAIR','DAIR'])]:
            sheet(out,pair,title+'   /   contact',[(k,[max(1,a-4),a,b-1,22 if k=='DSMASH' else b+2,a]) for k in slots for _,n,a,b,*_ in [STRIKES[k]]],.20)
        sheet(out,pair,'Finals   /   throws and presentation',[(k,[0,n//4,n//2,3*n//4,n//2]) for k in ['GRAB_PULL','THROW_F','THROW_B','TAUNT','ENTRY_START','MENU_VICTORY_1','MENU_VICTORY_2','MENU_VICTORY_3','MENU_LOSE'] for n,_ in [SLOTS[k]]],.197)
        samples=[['WALK_SLOW','WALK_MEDIUM','RUN_BRAKE','TURN','JUMP_SQUAT','JUMP_B','AIR_JUMP_F','FALL_AERIAL','LANDING_LIGHT','LANDING_HEAVY'],
                 ['CROUCH_IDLE','CROUCH_END','USP_AIR','LANDING_SPECIAL','GRAB','ENTRY_END','MENU_WAIT','MENU_SELECTED'],
                 ['FTILT_HIGH','FTILT_MID_HIGH','FTILT_MID_LOW','FTILT_LOW','FSMASH_HIGH','FSMASH_MID_HIGH','FSMASH_MID_LOW','FSMASH_LOW'],
                 ['LANDING_'+k for k in ('NAIR','FAIR','BAIR','UAIR','DAIR')]]
        for i,keys in enumerate(samples):
            contact_sheet(out,pair,i,keys)
    return pair

def contact_sheet(out,pair,i,keys):
    w,h=121,110
    canvas=Image.new('RGB',(w*7,len(keys)*h),'#233949')
    d=ImageDraw.Draw(canvas)
    views=[]
    for r,k in enumerate(keys):
        n=SLOTS[k][0]
        label(d,4,r*h+1,k,10)
        d.line((0,r*h+h-5,w*7,r*h+h-5),fill='#56737c')
        for t in [0,round(n*.17),round(n*.33),round(n*.5),round(n*.66),round(n*.83),n]:
            views.append(view(k+str(t),-72,1,w,h,h-5,.107,-40))
    for j,img in enumerate(render(pair,views,1)):
        canvas.paste(img,(j%7*w,j//7*h),img)
    canvas.save(out/f'coverage-{i}.png')
if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    inspect(HOME/sys.argv[1])
