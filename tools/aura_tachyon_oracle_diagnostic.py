"""AURA × TACHYON: source-pinned, retrospective diagnostic only."""
import argparse, hashlib, json, math
from pathlib import Path
from aura_5d_spiral_v2 import run as spiral

PIN="f4bdb006ba6dee2aaf342fd28ce2c0f5832f5aeb"
SOURCE="https://github.com/Hawkar-usls/Demi_Head/blob/ba5ac8259c11789a1ebc8f42e6e8bc7483f8948f/research/tachyon/r6i_aifc_result_20261130.json"
def require(ok,msg):
    if not ok: raise ValueError(msg)
def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def number(x):
    require(type(x) in (float,int) and math.isfinite(x) and x>=0,"INVALID_METRIC")
    return x
def build(raw):
    require(blob(raw)==PIN,"SOURCE_BLOB_MISMATCH")
    r=json.loads(raw)
    require(r["id"]=="TACHYON_R6I_AIFC_MAXIMUM_CHALLENGE_RESULT","WRONG_RECEIPT")
    report={}
    for bank in ("replay","fresh","stress"):
        a=r["oracle"][bank];base=number(a["scores"]["r6c"]["mae"]);live=number(a["scores"]["r6h80"]["mae"])
        opt={k:number(a["oracle_mae"][k]) for k in ("8","44","80")}
        require(a["n"]==600 and opt["8"]>=opt["44"]>=opt["80"],"ORACLE_MONOTONICITY")
        regret=number(a["regret"]["selection80"])
        require(abs(live-opt["80"]-regret)<1e-9,"REGRET_IDENTITY")
        report[bank]={"n":a["n"],"baseline_mae":base,"live_mae":live,"retrospective_lower_envelope":opt,"selection_regret":regret}
    a=report["fresh"]
    text=(f"Historical R6I diagnostic: fresh R6C MAE {a['baseline_mae']:.8f}, R6H {a['live_mae']:.8f}, retrospective cap80 {a['retrospective_lower_envelope']['80']:.8f}. "
          f"However, retrospective oracle uses resolved targets and cannot guide the same live trial. Selection regret {a['selection_regret']:.8f}. "
          "Which prospective control separates expert degradation from routing and synthesis under an identical budget?")
    graph=spiral({"text":text,"source_ref":SOURCE,"generation":1})
    require(graph["axes"]["D5_SPIRAL_ABSTRACTION"]["final_origin_prime_authority"] is False,"AUTHORITY_ESCALATION")
    return {"schema":"janus.aura.tachyon.oracle_diagnostic.v1","source":SOURCE,"source_git_blob":PIN,"source_sha256":hashlib.sha256(raw).hexdigest(),
            "historical":report,"spiral":graph,"next_test_candidates":["fixed R6C experts and weighting","family-disjoint route student","equal measured budget baseline","independent unseen evaluation"],
            "retrospective_only":True,"runtime_prediction_authority":False,"training_authorized":False,"forecast_resolution_authority":False,"aifc_admission_authority":False,"production_write":False}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("receipt",type=Path);args=p.parse_args()
    print(json.dumps(build(args.receipt.read_bytes()),ensure_ascii=False,indent=2,allow_nan=False))
