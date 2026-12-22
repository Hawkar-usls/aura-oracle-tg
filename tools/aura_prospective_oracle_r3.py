"""AURA prospective route loss student. Only resolved development labels enter fit."""
import numpy as np
ROUTES=((),(4,),(5,),(4,5))
COST=(4,40,40,76)
def design(x,mu,sd):
    z=np.clip((np.asarray(x,dtype=float)-mu)/sd,-5,5)
    return np.concatenate((np.ones((*z.shape[:-1],1)),z,z*z),axis=-1)
def fit(features,losses,lam):
    x=np.asarray(features,dtype=float);y=np.asarray(losses,dtype=float)
    if x.ndim!=2 or y.shape!=(len(x),4) or not np.isfinite(x).all() or not np.isfinite(y).all() or (y<0).any():raise ValueError("invalid development data")
    mu=x.mean(axis=0);sd=np.maximum(x.std(axis=0),1e-6);z=design(x,mu,sd)
    reg=np.eye(z.shape[1])*lam;reg[0,0]=0
    # Learn excess loss relative to the cheap route, not absolute target values.
    w=np.linalg.solve(z.T@z+reg,z.T@(y-y[:,[0]]))
    return {"mu":mu.tolist(),"sd":sd.tolist(),"w":w.tolist(),"lambda":lam}
def predict(model,x):
    z=design(x,np.asarray(model["mu"]),np.asarray(model["sd"]))
    return (z@np.asarray(model["w"])).tolist()
def select(model,x,cap,penalty):
    p=predict(model,x)
    legal=[i for i,c in enumerate(COST) if c<=cap]
    if not legal:raise ValueError("budget too small")
    i=min(legal,key=lambda i:(p[i]+penalty*COST[i],COST[i],i))
    return ROUTES[i],p
