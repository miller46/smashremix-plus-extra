"""Original mechanical effects and local synthetic scratch dialogue, mono 16 kHz."""
import numpy as np
import subprocess,wave
from pathlib import Path
RATE=16000

def write(file,x):
    peak=max(1e-6,abs(x).max())
    with wave.open(str(file),'wb') as f:
        f.setparams((1,2,RATE,0,'NONE','none'))
        f.writeframes((22000*x/peak).astype('<i2').tobytes())

def sound(path,cfg):
    out=path/'sounds'
    out.mkdir(exist_ok=True)
    rng=np.random.default_rng(84)
    t=np.arange(8400)/RATE
    motor=np.zeros_like(t)
    for i,start in enumerate([0,.066,.121,.173,.215]):
        u=t-start
        phase=2*np.pi*(u*(630-i*61)-1330*u*u)
        envelope=(u>=0)*np.exp(-np.maximum(0,u)*26)
        motor+=(np.sin(phase)+.29*np.sin(3*phase)+.27*rng.normal(size=t.size))*envelope
    u=np.maximum(0,t-.196)
    motor+=(1.6*np.sin(2*np.pi*(139*u-137*u*u))+.6*rng.normal(size=t.size))*(u>0)*np.exp(-18*u)
    write(out/'shift.wav',motor)
    write(out/'steel.wav',(np.sin(2*np.pi*(220*t-450*t*t))+.46*np.sin(9862*t)+
          .86*rng.normal(size=t.size))*np.exp(-23*t))
    t=np.arange(12320)/RATE
    whine=2*np.pi*(59*t+101*t*t)
    write(out/'diesel.wav',(np.sin(whine)+.34*np.sin(3.01*whine)+.34*rng.normal(size=t.size))*np.sin(np.pi*t/t[-1])**.75)
    for name,line in [('announcer','Optimus Prime!'),('kind','Well done.')]:
        raw=path.parents[1]/(name+'-voice.wav')
        cmd="""$v=New-Object -ComObject SAPI.SpVoice
$v.Voice=$v.GetVoices('Name=Microsoft David Desktop').Item(0)
$v.Rate=1
$f=New-Object -ComObject SAPI.SpFileStream
$f.Format.Type=18
$f.Open('"""+str(raw)+"""',3,$false)
$v.AudioOutputStream=$f
[void]$v.Speak('"""+line+"""')
$f.Close()"""
        subprocess.run(['powershell.exe','-NoProfile','-Command',"$ErrorActionPreference='Stop';"+cmd],check=True,timeout=25)
        with wave.open(str(raw)) as stream:
            assert stream.getnchannels()==1 and stream.getsampwidth()==2
            x=np.frombuffer(stream.readframes(stream.getnframes()),'<i2').astype(float)
            idx=np.where(abs(x)>200)[0]
            x=x[max(0,idx[0]-200):idx[-1]+400]
            ratio=.94 if name=='announcer' else .8
            y=np.interp(np.arange(0,len(x),stream.getframerate()*ratio/RATE),np.arange(len(x)),x)
            y=np.pad(y,(0,1280))
            y=y+.27*np.roll(y,388)+.16*np.roll(y,786)
            if name=='kind':y*=.89+.11*np.cos(np.arange(len(y))*2*np.pi*54/RATE)
            write(out/(name+'.wav'),y)
    cfg['sounds']={'7F41':'announcer','7F42':'kind','7F43':'steel','7F44':'diesel','7F45':'shift'}
    cfg['announcer_fgm']='7F41'
    for k in ('death_fgm','death_fgm_2','star_ko_fgm','damaged_fgm','heavy_lift_fgm'):
        cfg['attributes'][k]='7F43'
