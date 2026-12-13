import urllib.request, urllib.parse, time, re, json, xml.etree.ElementTree as ET
A=['resume','résumé','"curriculum vitae"','CV','hiring','recruitment','"job applicant"','"applicant tracking"','"candidate screening"']
B=['"prompt injection"','"keyword stuffing"','adversarial','manipulation','strategic','"AI-generated"','"LLM-generated"','gaming','fraud','deepfake','"hidden text"']
ns={'a':'http://www.w3.org/2005/Atom'}
out={}; log=[]
for a in ['resume','résumé','hiring','recruitment','"job applicant"','"applicant tracking"','"candidate screening"','"cover letter"']:
    for b in B:
        q=f'ti:{a} AND abs:{b}'
        url="https://export.arxiv.org/api/query?"+urllib.parse.urlencode({"search_query":q,"max_results":100})
        for t in range(5):
            try: x=urllib.request.urlopen(url,timeout=60).read(); break
            except Exception: time.sleep(5*(t+1))
        root=ET.fromstring(x); n=0
        for e in root.findall('a:entry',ns):
            aid=e.find('a:id',ns).text.split('/abs/')[-1]
            out.setdefault(re.sub(r'v\d+$','',aid),{"id":aid,"title":" ".join(e.find('a:title',ns).text.split()),"year":int(e.find('a:published',ns).text[:4]),
               "abstract":" ".join(e.find('a:summary',ns).text.split()),"authors":[au.find('a:name',ns).text for au in e.findall('a:author',ns)],"venue":"arXiv","doi":"https://doi.org/10.48550/arxiv."+re.sub(r'v\d+$','',aid)})
            n+=1
        log.append((q,n)); time.sleep(3.1)
json.dump(list(out.values()),open('arxiv.json','w'),ensure_ascii=False); json.dump(log,open('arxiv_log.json','w'))
print(len(out), sum(n for _,n in log))
