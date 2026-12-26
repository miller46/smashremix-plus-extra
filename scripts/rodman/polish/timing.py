"""Drive both action markers and runtime decisions from these tick numbers."""
JABS={
    'JAB_1':(14,5,8,3,[(10,16,0,0,58),(9,48,0,0,67)]),
    'JAB_2':(15,6,9,3,[(16,16,0,0,60),(15,46,0,0,65)]),
    'JAB_3':(26,9,13,6,[(10,16,0,0,54),(16,16,0,0,54),(9,44,0,0,63)])}
KIT={k:(n,dict(HIT_ON=a,HIT_OFF=b,**(dict(CHAIN_OPEN=b,CHAIN_CLOSE=n-1) if k!='JAB_3' else {})))
     for k,(n,a,b,_,_) in JABS.items()}
for side in ['GROUND','AIR']:
    KIT['BOXOUT_'+side]=(38,dict(BALL_SHOW=2,HIT_ON=13,IMPACT=16,BALL_HIDE=19,HIT_OFF=20))
