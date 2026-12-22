"""AURA R5 architecture selector; all learning labels are resolved development data."""
import numpy as np
from aura_prospective_oracle_r3 import design
def fit(x,delta,lam):
    x=np.asarray(x,float);y=np.asarray(delta,float)
    if x.ndim!=2 or y.shape!=(len(x),2) or not np.isfinite(x).all() or not np.isfinite(y).all():raise ValueError("invalid development data")
    mu=x.mean(0);sd=np.maximum(x.std(0),1e-6);z=design(x,mu,sd)
    reg=np.eye(z.shape[1])*lam;reg[0,0]=0
    w=np.linalg.solve(z.T@z+reg,z.T@y)
    return {"mu":mu.tolist(),"sd":sd.tolist(),"w":w.tolist(),"lambda":lam}
def predict(m,x):
    p=design(x,np.asarray(m["mu"]),np.asarray(m["sd"]))@np.asarray(m["w"])
    if p.shape!=(2,) or not np.isfinite(p).all():raise ValueError("invalid observation")
    return p.tolist()
def select(m,x,penalty,bias):
    loss,cost=predict(m,x)
    return 6 if loss+penalty*cost<bias else 4
