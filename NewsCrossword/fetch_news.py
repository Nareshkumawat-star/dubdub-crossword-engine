"""Fetch public, free, date-verified articles from Indian Express's daily archive.
Store full text locally (ignored by git); export only article URLs/dates as manifest.
Respect ordinary site errors; skip paywalled, missing-date and unavailable articles.
"""
import argparse,concurrent.futures,html,json,re,time,urllib.request,hashlib
from collections import Counter
from datetime import date
from pathlib import Path
BASE=Path(__file__).resolve().parent
USER_AGENT="NewsCrosswordResearch/1.0 (public news archive for private evaluation)"
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":USER_AGENT})
    with urllib.request.urlopen(req,timeout=20) as r:return r.read().decode("utf-8","replace")
def clean(s):return re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",s))).strip()
def topic(u):
    if "/article/sports/" in u:return "sports"
    if "/article/entertainment/" in u:return "entertainment"
    if any("/article/"+x+"/" in u for x in ("india","world","business","technology","political-pulse","explained","cities")):return "current_affairs"
    return "other"
def candidates(day):
    dt=date.fromisoformat(day); base=f"https://indianexpress.com/archive/{dt:%Y/%m/%d}/"
    links={}; count=Counter()
    for page in range(1,6):
        try:s=get(base if page==1 else base+f"page/{page}/")
        except Exception as e: print(f"Archive page {page}: {type(e).__name__}",flush=True);continue
        for u,t in re.findall(r'<a[^>]+href=["\']([^"\']+/article/[^"\']+)["\'][^>]*>(.*?)</a>',s,re.S|re.I):
            t=clean(t); cat=topic(u)
            if not t or cat=="other" or u in links or "live updates" in t.lower() or re.search(r"\b(killed|death|dead|attack|murder|shooting|assault|crash|bomb|rape|abuse)\b",t,re.I):continue
            if count[cat]>=14:continue
            links[u]=cat;count[cat]+=1
        if all(count[k]>=12 for k in ("sports","entertainment","current_affairs")):break
        time.sleep(.3)
    return links
def article(u,cat,day):
    try:s=get(u)
    except Exception:return None
    def walk(d):
        if isinstance(d,dict):
            if d.get("articleBody") and d.get("datePublished"): yield d
            for v in d.values():yield from walk(v)
        elif isinstance(d,list):
            for v in d:yield from walk(v)
    for m in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',s,re.S|re.I):
        try:d=json.loads(m.group(1))
        except Exception:continue
        for x in walk(d):
            if x["datePublished"][:10]!=day or str(x.get("isAccessibleForFree",False)).lower()!="true":continue
            body=clean(x["articleBody"]);title=clean(x.get("headline",""))
            if len(body)<250 or not title:continue
            return {"title":title,"url":u,"published_date":day,"topic":cat,"body":body}
    return None
def fetch(day,out):
    out.mkdir(parents=True,exist_ok=True)
    target=out/f"{day}.json"
    manifest=BASE/"sources";manifest.mkdir(exist_ok=True)
    mp=manifest/f"{day}.json"
    if target.exists():
        print(day,"local news cache exists; reusing",flush=True)
        return target
    old=json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else []
    links={a["url"]:a["topic"] for a in old} if old else candidates(day)
    print(day,"archive candidates",Counter(links.values()),flush=True)
    results=[]
    # modest concurrency, no bypasses
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        for a in ex.map(lambda item:article(item[0],item[1],day),links.items()):
            if a:results.append(a)
    if old:
        expected={x["url"]:x for x in old}
        if len(results)!=len(old):raise RuntimeError("Archived source unavailable; exact reproduction blocked")
        for row in results:
            expected_sha=expected[row["url"]].get("body_sha256")
            if expected_sha and hashlib.sha256(row["body"].encode()).hexdigest()!=expected_sha:
                raise RuntimeError("Article text changed; exact reproduction blocked: "+row["url"])
    counts=Counter(a["topic"] for a in results)
    print(day,"verified free articles",counts,flush=True)
    if any(counts[k]<3 for k in ("sports","entertainment","current_affairs")):raise RuntimeError(f"Insufficient date-verified articles: {counts}")
    target.write_text(json.dumps(results,indent=2,ensure_ascii=False)+"\n",encoding="utf-8",newline="\n")
    mp.write_text(json.dumps([{k:v for k,v in a.items() if k!="body"} | {"body_sha256":hashlib.sha256(a["body"].encode()).hexdigest()} for a in results],indent=2,ensure_ascii=False)+"\n",encoding="utf-8",newline="\n")
    return target
def main():
    p=argparse.ArgumentParser();p.add_argument("dates",nargs="+");p.add_argument("--out",type=Path,default=BASE/"news")
    a=p.parse_args()
    for day in a.dates:fetch(day,a.out)
if __name__=="__main__":main()
