"""Offline 60 Hz turntable and frame scrubber driven only by the compiled package's tracks."""
from review import *
def main(v):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    out=D/v;pkg=out/'Zangief'
    keys=list(read(pkg/'animation_sources.json'))
    first='FAIR' if 'FAIR' in keys else 'SPD_HOLD'
    actors=[actor(pkg,[first]+[k for k in keys if k!=first]),
            actor(D/'old',['IDLE','SPD_HOLD','SPD_START','LARIAT_GROUND','TILT_D'])]
    model=dict(actors=actors,width=640,height=504,scale=.51,ground=465)
    s=(Path(__file__).parent/'studio.html').read_text(encoding='utf8')
    data=json.dumps(model,separators=(',',':'))
    s=s.replace('@@raster',RASTER.read_text()).replace('@@data',data).replace('@@version',v)
    (out/'Zangief.html').write_text(s,encoding='utf8')
    for name,slots in [('gallery',['MENU_SELECTED','DTILT','FAIR','THROW_B','LARIAT_GROUND','SPD_HOLD']),
                       ('ring',['SPD_START','SPD_HOLD','SPD_RECOVERY'])]:
        shots=[]
        for k in slots:
            if k not in keys:continue
            n=actors[0]['clips'][k]['n']
            if k=='SPD_HOLD':n=38
            if k=='SPD_START':n=7
            if k=='MENU_SELECTED':n=min(n,65)
            shots.extend([[0,k,t,-20 if k.startswith('MENU') else -90] for t in range(0,n,2)])
        pics=[]
        for i in range(0,len(shots),20):pics+=render(actors[:1],shots[i:i+20],352,304,.312)
        pics[0].save(out/(name+'.gif'),save_all=True,append_images=pics[1:],loop=0,
                     duration=[30 if i%3!=2 else 40 for i in range(len(pics))],disposal=2)
    print('Turntable and reel',len(keys),flush=True)
if __name__=='__main__':main(sys.argv[1])
