import json, sys, urllib.request, urllib.parse, time
def abstract(w):
    ii=w.get("abstract_inverted_index")
    if not ii: return ""
    return " ".join(t for _,t in sorted((p,t) for t,ps in ii.items() for p in ps))
def q(title, n=3):
    url="https://api.openalex.org/works?"+urllib.parse.urlencode({"filter":"title.search:"+title.replace(",",""),"per-page":n})
    for t in range(6):
        try: return json.load(urllib.request.urlopen(url,timeout=60))["results"]
        except Exception as e: time.sleep(4*(t+1))
    return []
if __name__=="__main__":
    out=[]
    for t in sys.argv[1:]:
        for w in q(t):
            src=((w.get("primary_location") or {}).get("source") or {})
            rec={"q":t,"id":w["id"],"title":w["title"],"year":w["publication_year"],"venue":src.get("display_name"),"doi":w.get("doi"),
                 "authors":[a["author"]["display_name"] for a in w.get("authorships",[])],"cites":w.get("cited_by_count"),"abstract":abstract(w),
                 "biblio":w.get("biblio"),"type":w.get("type")}
            out.append(rec); print(f"[{t[:40]}] {rec['year']} | {rec['title'][:110]} | {rec['venue']} | {rec['doi']} | {', '.join(rec['authors'][:3])}")
        time.sleep(1.2)
    old=[]
    try: old=json.load(open("extra.json"))
    except: pass
    json.dump(old+out,open("extra.json","w"),ensure_ascii=False)
