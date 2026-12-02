"""AURA R6A: conservative switch utility over frozen R5/R6 proposals."""
import math
from aura_architecture_router_r5 import fit,predict

def features(stage,checkpoint,proposal):
    if checkpoint not in (4,6) or proposal not in (4,6):raise ValueError("invalid architecture")
    out=list(stage)+[float(checkpoint==6),float(proposal==6)]
    if len(out)!=38 or not all(math.isfinite(v) for v in out):raise ValueError("invalid features")
    return out

def decide(model,x,checkpoint,proposal,penalty,margin):
    if checkpoint==proposal:return checkpoint,{"reason":"AGREEMENT","utility":None}
    delta_loss,delta_cost=predict(model,x)
    utility=-(delta_loss+penalty*delta_cost)
    if not math.isfinite(utility):raise ValueError("nonfinite utility")
    accept=utility>margin
    return (proposal if accept else checkpoint),{"reason":"SWITCH" if accept else "KEEP_CHECKPOINT","utility":utility}
