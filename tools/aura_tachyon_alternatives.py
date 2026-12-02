"""AURA alternatives R2: historical route discrimination, no prospective labels."""
import argparse,json,math
from pathlib import Path
from aura_tachyon_oracle_diagnostic import build
from aura_semantic_predictive_core_v2 import choose_question,update_candidates

ROUTES={"80:()":(0,0),"80:(4,)":(1,0),"80:(5,)":(0,1),"80:(4, 5)":(1,1)}
def alternatives(raw):
    audit=build(raw)
    source=json.loads(raw)
    output={}
    for bank in ("replay","fresh","stress"):
        counts=source["oracle"][bank]["oracle_routes"]
        n=audit["historical"][bank]["n"]
        if sum(counts.get(k,0) for k in ROUTES)!=n:raise ValueError("ROUTE_COUNT_MISMATCH")
        hypotheses=[{"id":k,"weight":counts.get(k,0)/n,"features":{"GLOBAL_BENEFICIAL_IN_OPTIMAL_ROUTE":g,"LOCAL_BENEFICIAL_IN_OPTIMAL_ROUTE":l,"BOTH_IN_OPTIMAL_ROUTE":g*l,"STOP_IS_OPTIMAL":int(not(g or l))}} for k,(g,l) in ROUTES.items() if counts.get(k,0)>0]
        q=choose_question(hypotheses)
        branches={a:update_candidates(hypotheses,q["feature"],a) for a in ("YES","NO","UNKNOWN")} if q["status"]=="QUESTION_READY" else {}
        output[bank]={"historical_route_distribution":hypotheses,"question":q,"hypothetical_updates":branches,"observed_answer":None}
    return {"schema":"janus.aura.tachyon.alternative_space.v1","source_git_blob":audit["source_git_blob"],"historical":output,"interpretation":"Question gain describes historical oracle route classes. Answers are hypothetical and not observable pre-target by this adapter. These distributions are disclosed test diagnostics and are forbidden as training labels or live priors.","live_route_authority":False,"training_authorized":False,"admission_authority":False,"production_write":False}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("receipt",type=Path);a=p.parse_args();print(json.dumps(alternatives(a.receipt.read_bytes()),indent=2,ensure_ascii=False,allow_nan=False))
