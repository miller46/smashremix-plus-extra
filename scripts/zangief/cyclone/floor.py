"""Measure packed, articulated surfaces against the nominal floor."""
if __package__:from .review import *
else:from review import *
def probe(v,keys):
    pkg=D/v/'Zangief'
    g=geometry(pkg)
    xyz=np.frombuffer(base64.b64decode(g['verts']),'<f4').reshape(-1,4)
    parts={j:np.column_stack((xyz[xyz[:,0]==j,1:],np.ones(sum(xyz[:,0]==j)))) for j in np.unique(xyz[:,0]).astype(int)}
    for k in keys:
        world=frames(pkg,k)
        low={j:np.min(world[:,j,1,:]@pts.T,axis=1) for j,pts in parts.items()}
        print(k,[(int(j),round(min(y)),int(y.argmin())) for j,y in low.items() if min(y)<-4])
        for t in {'DTILT':[10,13,15],'DSMASH':[24,26],'LANDING_DAIR':[2],'LANDING_NAIR':[2]}.get(k,[]):
            print(t,[(int(j),round(y[t])) for j,y in low.items() if y[t]<40])
if __name__=='__main__':probe(sys.argv[1],sys.argv[2:])
