"""Audit outputs independently, including provenance, feedback and held-out split."""
from __future__ import annotations
import argparse,json,hashlib
from datetime import date,timedelta
from pathlib import Path
from starter.check_puzzle import check,LIMIT
from engine import adapt
def read(p):return json.loads(p.read_text(encoding="utf-8"))
def insist(ok,why):
    if not ok:raise ValueError(why)
def verify_puzzle(p,source_dir):
    errs=check(p); insist(not errs,str(errs))
    sources=read(source_dir/f'{p["news_date"]}.json')
    lookup={s["url"]:s for s in sources}
    seen=set()
    for w in p["words"]:
        url=w["source"]["url"]
        insist(url in lookup,"source not in verified manifest")
        insist(url not in seen,"duplicate article")
        seen.add(url)
        a=lookup[url]
        insist((a["title"],a["published_date"],a["topic"])==(w["source"]["title"],p["news_date"],w["topic"]),"source mismatch")
    for x in p["plays"]:
        ids=[a["word"] for a in x["attempts"]]
        insist(len(ids)==len(set(ids))<=8,"repeated or excessive attempts")
        insist(x["gave_up"] or len(ids)==8,"player stopped without crossing miss limit")
    return p["news_date"]
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,default=Path("output"));ap.add_argument("--sources",type=Path,default=Path("sources"))
    ap.add_argument("--submission-date");a=ap.parse_args();o=a.output
    log=read(o/"improvement_log.json")
    insist(len(log)==5,"expected five rounds")
    train=set()
    previous=None
    for i,row in enumerate(log,1):
        p=read(o/"training"/f"round-{i}.json")
        d=verify_puzzle(p,a.sources)
        insist(p["puzzle_id"]==f"training-{i}" and row["round"]==i and row["news_date"]==d,"log metadata mismatch")
        insist(d not in train,"reused training day")
        train.add(d)
        if previous is not None:insist(row["before"]==previous,"manual policy change between rounds")
        recalculated=adapt(dict(row["before"]),p)
        insist(recalculated=={k:v for k,v in row.items() if k not in ("round","news_date")},"log not derived from actual plays")
        previous=row["after"]
    insist(read(o/"learned_policy.json")==previous,"final policy mismatch")
    print("PASS five training rounds, exact feedback continuity, source manifests")
    if a.submission_date:
        final=set()
        for i in range(1,4):
            p=read(o/f"final-{i}.json");d=verify_puzzle(p,a.sources)
            insist(p["puzzle_id"]==f"final-{i}" and d not in train and d not in final,"invalid holdout")
            final.add(d)
            base=read(o/"baseline"/f"baseline-{i}.json");insist(verify_puzzle(base,a.sources)==d,"baseline date mismatch")
            row=read(o/"baseline"/f"comparison-{i}.json")
            scores=lambda z:{x["persona"]:x["words_solved"] for x in z["plays"]}
            err=lambda z:sum(abs(v-5.5) for v in scores(z).values())/3
            insist(row["adaptive_scores"]==scores(p) and row["frozen_scores"]==scores(base) and row["adaptive_error"]==err(p) and row["frozen_error"]==err(base),"comparison mismatch")
            print("PASS",p["puzzle_id"],d,scores(p),"baseline",scores(base))
        prior=(date.fromisoformat(a.submission_date)-timedelta(days=1)).isoformat()
        insist(prior in final,"day before submission missing")
        print("PASS all holdout dates distinct, disjoint, prior day included")
if __name__=="__main__":main()
