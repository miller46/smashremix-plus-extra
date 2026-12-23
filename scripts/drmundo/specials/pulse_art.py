"""An expanding green pulse and a bright cardiogram, fading into separate shards."""
import math
def burst(n):
    groups=[]
    hot='F0FFB9' if n<6 else '9DFF64'
    dark='27DF79' if n<7 else '17B89D'
    r=99+36*n-1.08*n*n
    # Three separated arcs. Each of their wedges stretches and then narrows.
    for group in range(3):
        verts=[];faces=[]
        for i in range(7):
            a=math.pi*2*(group/3+i/21)+.04*n
            for j in range(2):
                w=(17+7*math.sin(i*math.pi/6))*(1-n/12)
                q=r+(1 if j else -1)*w
                verts.append((round(q*math.cos(a)),round(q*.81*math.sin(a)),260,hot if j==0 else dark))
            if i:
                k=i*2;faces.extend([(k-2,k-1,k),(k,k-1,k+1)])
        groups.append((verts,faces))
    if n<9:
        verts=[];faces=[]
        for i,(x,y) in enumerate([(-206,0),(-80,0),(-40,48),(0,-97),(48,128),(79,0),(206,0)]):
            for dy in (-1,1):
                verts.append((round(x*(.6+.075*n)),round(y*(1-n/12)+dy*(15-n)),280,'F6FFDC' if dy==1 else '85FF3C'))
            if i:
                k=i*2;faces.extend([(k-2,k-1,k),(k,k-1,k+1)])
        groups.append((verts,faces))
    verts=[];faces=[]
    for i in range(7):
        a=(i+.16)*math.pi*2/7
        for delta,distance,tone in [(0,9,dark),(.040,39,hot),(0,85,hot),(-.040,39,dark)]:
            q=r+distance*(1-n/13)
            verts.append((round(q*math.cos(a+delta)),round(q*.86*math.sin(a+delta)),262,tone))
        k=4*i;faces.extend([(k,k+1,k+2),(k,k+2,k+3)])
    groups.append((verts,faces))
    return groups
