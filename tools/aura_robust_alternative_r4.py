"""AURA R4: robust conditional route regret, development-only fit."""
import numpy as np
from aura_prospective_oracle_r3 import fit as fit_r3,predict
ROUTES=((),(4,),(5,),(4,5))
def fit(features,losses,lam):
    model=fit_r3(features,losses,lam)
    return model
def distance(model,x):
    z=(np.asarray(x,dtype=float)-np.asarray(model["mu"]))/np.asarray(model["sd"])
    if not np.isfinite(z).all():raise ValueError("invalid causal features")
    return float(np.sqrt(np.mean(z*z)))
def select(model,x,cost,penalty,ood_threshold=None,margin_threshold=None,guard=False):
    if len(cost)!=4 or not all(np.isfinite(cost)) or any(c<0 for c in cost):raise ValueError("invalid costs")
    p=np.asarray(predict(model,x),dtype=float)
    if not np.isfinite(p).all():raise ValueError("invalid predicted losses")
    objective=p+penalty*np.asarray(cost)
    order=sorted(range(4),key=lambda j:(objective[j],cost[j],j))
    gap=float(objective[order[1]]-objective[order[0]])
    d=distance(model,x)
    reasons=[]
    if guard and ood_threshold is not None and d>ood_threshold:reasons.append("OOD")
    if guard and margin_threshold is not None and gap<margin_threshold:reasons.append("LOW_MARGIN")
    j=3 if reasons else order[0]
    return ROUTES[j],{"distance":d,"margin":gap,"guard":reasons,"proposed_route":ROUTES[order[0]]}
