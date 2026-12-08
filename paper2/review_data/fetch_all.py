import json, urllib.request, urllib.parse, time
A='(resume OR resumes OR résumé OR résumés OR "curriculum vitae" OR CV OR CVs OR "job applicant" OR "job applicants" OR "applicant tracking" OR "candidate screening" OR "hiring" OR "personnel selection" OR "recruitment screening")'
B='("prompt injection" OR "keyword stuffing" OR "hidden text" OR adversarial OR manipulation OR manipulations OR "strategic" OR gaming OR "AI-generated" OR "LLM-generated" OR "ChatGPT" OR "generative AI" OR "large language model" OR fraud OR faking OR deepfake OR "impression management")'
B2='("prompt injection" OR "keyword stuffing" OR "hidden text" OR adversarial OR manipulation OR manipulations OR "strategic behavior" OR "strategic manipulation" OR gaming OR "AI-generated" OR "LLM-generated" OR "AI-written" OR fraud OR faking OR deepfake OR "impression management" OR "AI-assisted" OR "AI assistance")'
S={"S1":f"title.search:{A} AND {B}","S2":f"title.search:{A},title_and_abstract.search:{B2}"}
def abstract(w):
    ii=w.get("abstract_inverted_index")
    if not ii: return ""
    pos=sorted((p,t) for t,ps in ii.items() for p in ps); return " ".join(t for _,t in pos)
recs={}; counts={}
def get(url):
    for t in range(8):
        try: return json.load(urllib.request.urlopen(url,timeout=90))
        except Exception as e: print("retry",t,e,flush=True); time.sleep(5*(t+1))
    raise SystemExit("gave up")
for k,f in S.items():
    page=1; cur=True
    while cur:
        url="https://api.openalex.org/works?"+urllib.parse.urlencode({"filter":f+",publication_year:2015-2026","per-page":200,"page":page})
        r=get(url); counts[k]=r["meta"]["count"]
        for w in r["results"]:
            src=((w.get("primary_location") or {}).get("source") or {})
            d=recs.setdefault(w["id"],{"id":w["id"],"doi":w.get("doi"),"title":w.get("title") or "","year":w.get("publication_year"),
               "venue":src.get("display_name"),"type":w.get("type"),"cites":w.get("cited_by_count"),
               "authors":[a["author"]["display_name"] for a in w.get("authorships",[])],"abstract":abstract(w),"found_by":[]})
            d["found_by"].append(k)
        cur=len(r["results"])==200; page+=1
        print(k,len(recs),flush=True); time.sleep(3)
json.dump(list(recs.values()),open("records.json","w"),ensure_ascii=False)
json.dump({"date":"2026-11-29","queries":S,"counts":counts,"unique":len(recs)},open("search_protocol.json","w"),indent=1,ensure_ascii=False)
print(counts,len(recs))
