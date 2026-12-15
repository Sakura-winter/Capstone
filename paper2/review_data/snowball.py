import json, os, urllib.request, urllib.parse, time, re
def get(url):
    for t in range(8):
        try: return json.load(urllib.request.urlopen(url,timeout=90))
        except Exception as e: time.sleep(4*(t+1))
    return None
def abstract(w):
    ii=w.get("abstract_inverted_index")
    if not ii: return ""
    return " ".join(t for _,t in sorted((p,t) for t,ps in ii.items() for p in ps))
def slim(w):
    src=((w.get("primary_location") or {}).get("source") or {})
    return {"id":w["id"],"doi":w.get("doi"),"title":w.get("title") or "","year":w.get("publication_year"),"venue":src.get("display_name"),
            "type":w.get("type"),"cites":w.get("cited_by_count"),"authors":[a["author"]["display_name"] for a in w.get("authorships",[])],"abstract":abstract(w)}
# OpenAlex ids of included studies: resolve by DOI
bib=open(os.environ.get('REFERENCES_BIB','references.bib')).read()   # the review's BibTeX file
exec(open('included.py').read())
keys=[s[0] for s in S]
dois={}
for k in keys:
    m=re.search(r"@\w+\{"+k+r",.*?(?:doi = \{([^}]*)\}|\n\})",bib,re.S)
    if m and m.group(1): dois[k]=m.group(1)
seeds={}
for k,d in dois.items():
    w=get("https://api.openalex.org/works/https://doi.org/"+urllib.parse.quote(d))
    if w: seeds[k]=w; time.sleep(0.5)
# titles without DOI
for k,t in [("zhang2026measuring","Measuring Real-World Prompt Injection Attacks in LLM-based Resume Screening"),("akdemir2025understanding","Understanding and Defending Against Resume-Based Prompt Injections in HR AI"),("cui2025signaling","Signaling in the Age of AI: Evidence from Cover Letters"),("lopez2026behavioveri","BehavioVeri")]:
    r=get("https://api.openalex.org/works?"+urllib.parse.urlencode({"filter":"title.search:"+t.replace(",","").replace(":",""),"per-page":1}))
    if r and r["results"]: seeds[k]=r["results"][0]
print("seeds",len(seeds))
cand={}; back=0; fwd=0
for k,w in seeds.items():
    refs=w.get("referenced_works",[])
    for i in range(0,len(refs),50):
        ids="|".join(x.split("/")[-1] for x in refs[i:i+50])
        r=get("https://api.openalex.org/works?"+urllib.parse.urlencode({"filter":"openalex:"+ids,"per-page":50}))
        for x in (r or {}).get("results",[]): cand.setdefault(x["id"],slim(x)); back+=1
        time.sleep(0.4)
    r=get("https://api.openalex.org/works?"+urllib.parse.urlencode({"filter":"cites:"+w["id"].split("/")[-1],"per-page":200}))
    for x in (r or {}).get("results",[]): cand.setdefault(x["id"],slim(x)); fwd+=1
    time.sleep(0.4)
json.dump(list(cand.values()),open("snowball.json","w"),ensure_ascii=False)
print("backward refs",back,"forward cites",fwd,"unique",len(cand))
