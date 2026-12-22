"""AURA R6: staged architectural choice using already computed shared probes.
No future target or evaluation label is accepted by inference.
"""
import math
from aura_architecture_router_r5 import fit,predict,select

def stage_features(preflight,cheap_features,proposed_route):
    if len(preflight)!=15 or len(cheap_features)!=19 or tuple(proposed_route) not in ((),(4,),(5,),(4,5)):
        raise ValueError("invalid stage")
    z=list(preflight)+list(cheap_features)+[float(4 in proposed_route),float(5 in proposed_route)]
    if not all(math.isfinite(v) for v in z):raise ValueError("nonfinite stage")
    return z

def choose(model,preflight,cheap_features,proposed_route,penalty,bias):
    return select(model,stage_features(preflight,cheap_features,proposed_route),penalty,bias)
