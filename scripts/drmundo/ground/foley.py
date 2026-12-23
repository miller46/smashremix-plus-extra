"""Short mono 16 kHz swings and a resonating steel strike for the mixer."""
from casebook import *
import wave,math,random,struct
def sound(name,length,level,seed):
    rng=random.Random(seed)
    sin=math.sin;exp=math.exp
    low=body=air=0.
    samples=[]
    for i in range(length):
        t=i/16000
        white=rng.random()*2-1
        air+=.72*(white-air)
        body+=.165*(white-body)
        low+=.048*(white-low)
        def ring(hz,decay):return sin(math.tau*hz*t)*exp(-decay*t)
        if name=='glove':
            # Leather snapping past the microphone before the collision.
            env=(1-exp(-76*t))*exp(-16*t)
            v=env*(1.8*body+.24*air+.30*sin(math.tau*(222*t-608*t*t))+
                .13*ring(630,17))
        elif name=='hew':
            # Air pushed ahead of the edge, then the descending whistle.
            env=(1-exp(-49*t))**3*exp(-12*t)
            w=max(0,t-.034)
            metal=sin(math.tau*(1240*w-1370*w*w))+.48*sin(math.tau*(1790*w-1740*w*w))
            v=env*(3.3*low+1.28*body+.50*sin(math.tau*(184*t-281*t*t))+
                .33*air+.155*metal*(1-exp(-75*w)))
        else:
            # Damped iron modes over a short impact into the ground.
            v=.63*sin(math.tau*(76*t+.84*(1-exp(-89*t))))*exp(-22*t)+.36*ring(165,27)
            v+=.18*ring(947,17)+.14*ring(1517,32)+.09*ring(2441,22)
            v+=.92*air*exp(-126*t)+.49*body*exp(-29*t)
        samples.append(v*min(1,i/16,(length-1-i)/400))
    gain=level*32767/max(map(abs,samples))
    with wave.open(str(PKG/'sounds'/(name+'.wav')),'wb') as f:
        f.setparams((1,2,16000,0,'NONE','not compressed'))
        f.writeframes(struct.pack('<%dh'%length,*(round(v*gain) for v in samples)))

def install_sounds():
    for args in [('glove',2672,.70,12),('hew',4736,.83,49),('clank',3472,.72,171)]:
        sound(*args)
    old=(SRC/'config.yaml').read_bytes()
    sep=b'\r\n' if b'\r\n' in old else b'\n'
    names=[b'  "7FC0": cleaver',b'  "7FC1": glove',b'  "7FC2": hew',b'  "7FC3": clank']
    assert old.count(names[0])==1
    (PKG/'config.yaml').write_bytes(old.replace(names[0],sep.join(names)))
