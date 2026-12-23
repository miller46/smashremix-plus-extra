"""Achilles study poses, in fighter units. +X left, +Y up, +Z forward."""
from pathlib import Path
import json
from math import cos, sin, sqrt, pi
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'artifacts/achilles/redesign/model'
SOURCE = ROOT/'artifacts/boris-r43-dec22/workspace/extra_characters/Achilles'
PROFILE = json.loads((SOURCE/'profile.json').read_text(encoding='utf8'))
NAMES = [j['name'] for j in PROFILE['joints']]
PARENT = [j['parent'] for j in PROFILE['joints']]
X,Y,Z = np.eye(3)
I = np.eye(3)
def v(*p): return np.array(p,dtype=float)
def unit(p): return p/np.linalg.norm(p)
def rx(a): return np.array(((1,0,0),(0,cos(a),-sin(a)),(0,sin(a),cos(a))))
def ry(a): return np.array(((cos(a),0,sin(a)),(0,1,0),(-sin(a),0,cos(a))))
def rz(a): return np.array(((cos(a),-sin(a),0),(sin(a),cos(a),0),(0,0,1)))
LIMBS = [(1,4,16),(-1,10,21)]
HIP,KNEE,ANKLE = 348,190,32
SHOULDER,ELBOW,HAND = 511,395,281
REST = np.zeros((26,3))
REST[:3] = [(0,HIP,0),(0,HIP,0),(0,390,0)]
REST[7:9] = [(0,539,0),(0,564,6)]
for s,a,h in LIMBS:
    REST[a-1:a+3] = [(s*94,y,0) for y in (SHOULDER,SHOULDER,ELBOW,HAND)]
    REST[h-1:h+4] = [(s*37,y,0) for y in (HIP,HIP,KNEE,ANKLE,ANKLE)]
REST[13] = REST[12]
REST[14] = (0,365,50)

def solve(p,q,pole,u,w,leg):
    dist = np.linalg.norm(q-p)
    assert abs(u-w)<dist<=u+w, (dist,p,q)
    e = (q-p)/dist
    f = unit(pole-e*(pole@e))
    along = (u*u-w*w+dist*dist)/(2*dist)
    mid = p+along*e+f*sqrt(max(0,u*u-along*along))
    side = unit(np.cross(f,e))*(1 if leg else -1)
    def basis(d):
        y=unit(-d)
        return np.stack((side,y,np.cross(side,y)),axis=1)
    return mid,basis(mid-p),basis(q-mid)

def pose(slot):
    m=np.zeros((26,3,4))
    def put(j,p,r=I):
        m[j,:,:3]=r
        m[j,:,3]=p
    def child(j,r):
        k=PARENT[j]
        put(j,m[k,:,3]+m[k,:,:3]@(REST[j]-REST[k]),r)
    if slot=='Bind':
        for j,p in enumerate(REST): put(j,p)
        return m
    running=slot=='Pursuit'
    stand=slot=='Fitting'
    select=slot=='Challenge'
    if stand:
        root=v(0,347,0)
        pelvis=chest=head=I
    elif running:
        root=v(0,338,0)
        pelvis=rx(.16)@ry(.22)
        chest=rx(.80)@ry(-.33)
        head=rx(.16)
    elif select:
        root=v(0,327,0)
        pelvis=ry(.10)
        chest=ry(-.13)@rx(.11)
        head=ry(-.14)@rx(-.015)
    else:
        root=v(0,307,0)
        pelvis=rx(.04)@ry(-.26)
        chest=rx(.26)@ry(-.46)
        head=rx(.075)@ry(-.03)
    put(0,root)
    child(1,pelvis)
    child(2,chest)
    child(7,head)
    child(8,head)
    for s,a,h in LIMBS:
        child(h-1,pelvis)
        hip=m[h-1,:,3]
        if stand:
            foot=v(s*54,32,0)
            toe,roll=s*.2,0
        elif running:
            # Full extension before contact. Lead leg and shield are opposite.
            foot=v(-43,167,249) if s<0 else v(40,199,-279)
            toe,roll=s*.06,(-.27 if s<0 else 1.06)
        else:
            foot=v(s*82,32,s*75) if select else v(s*70,32,134 if s>0 else -129)
            toe,roll=(.075 if s>0 else -.70),0
        knee,upper,lower=solve(hip,foot,ry(toe)@Z,158,158,True)
        put(h,hip,upper)
        put(h+1,knee,lower)
        put(h+2,foot,lower)
        put(h+3,foot,ry(toe)@rx(roll))
        child(a-1,chest)
        shoulder=m[a-1,:,3]
        if stand:
            child(a,rz(.48*s))
            child(a+1,rz(.40*s)@rx(-.24))
            child(a+2,ry(.68) if s>0 else ry(-.19)@rx(-1.26))
            continue
        if s>0:
            grip=shoulder+(v(-17,-60,168) if running else v(4,-68,160))
            pole=v(.85,-1,-.4)
            aim=ry(.50 if running else .56)@rx(-.13)
            if select:
                grip=shoulder+v(94,-112,105)
                aim=ry(.035)@rx(-.17)
        else:
            grip=shoulder+(v(-44,92,-90) if running else v(-52,-69,56))
            pole=v(-.54,-.40,-1)
            aim=ry(.018)@rx(.035 if running else -.21)
            if select:
                grip=shoulder+v(-102,-125,75)
                aim=ry(-.81)@rx(-1.19)
        elbow,upper,lower=solve(shoulder,grip,pole,116,114,False)
        put(a,shoulder,upper)
        put(a+1,elbow,lower)
        put(a+2,grip,aim)
    for j in (13,14,25): child(j,m[PARENT[j],:,:3])
    for j,k in enumerate(PARENT[1:],1):
        np.testing.assert_allclose(m[j,:,3],m[k,:,3]+m[k,:,:3]@(REST[j]-REST[k]),atol=1e-6)
    np.testing.assert_allclose(np.linalg.det(m[:,:,:3]),1,atol=1e-6)
    return m

SLOTS=['Guard','Pursuit','Challenge','Fitting','Bind']
