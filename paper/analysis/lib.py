import re, numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import ndcg_score
TOP_K=5
SKILLS=["python","java","javascript","c++","c","sql","postgresql","mysql","mongodb","flask","django","fastapi","react","html","css","node.js","aws","azure","gcp","docker","kubernetes","jenkins","linux","git","github","machine learning","deep learning","natural language processing","tensorflow","pytorch","pandas","numpy","rest api","microservices","devops","ci/cd","data analysis","data engineering"]
PAT={s:re.compile(r"(?<!\w)"+re.escape(s)+r"(?!\w)",re.I) for s in SKILLS}
def skills(t): t=str(t); return {s for s,p in PAT.items() if p.search(t)}
def load(path):
    df=pd.read_csv(path,dtype={"job_id":str,"resume_id":str},low_memory=False)
    df=df.dropna(subset=["job_id","resume_id","job_description","resume_text_clean","fit"]).copy()
    df["fit"]=df.fit.astype(str).str.lower().str.strip()
    df["relevance"]=df.fit.map({"low":0,"medium":1,"high":2})
    df=df.dropna(subset=["relevance"]).reset_index(drop=True); df["relevance"]=df.relevance.astype(int)
    return df
def eligible(df):
    st=df.groupby("job_id").agg(n=("resume_id","count"),lv=("relevance","nunique"))
    return set(st[(st.n>=2)&(st.lv>=2)].index)
def tfidf(df):
    v=TfidfVectorizer(stop_words="english",max_features=50000,ngram_range=(1,2),sublinear_tf=True,dtype=np.float32)
    J=v.fit_transform(df.job_description.astype(str)); R=v.transform(df.resume_text_clean.astype(str))
    return np.asarray(R.multiply(J).sum(axis=1)).ravel()
def coverage(df):
    out=[]
    for j,r in zip(df.job_description,df.resume_text_clean):
        a=skills(j); b=skills(r); out.append(len(a&b)/len(a) if a else 0.0)
    return np.array(out)
def per_job(df,col,elig):
    rows={}
    for jid,g in df.groupby("job_id",sort=False):
        if jid not in elig: continue
        a=g.relevance.to_numpy(); p=g[col].to_numpy(dtype=float)
        o=np.argsort(-p,kind="stable"); rr=a[o]
        pos=np.where(rr>0)[0]
        rows[jid]=(ndcg_score(a.reshape(1,-1),p.reshape(1,-1),k=TOP_K), 1/(pos[0]+1) if len(pos) else 0.0, np.mean(rr[:TOP_K]>0))
    return pd.DataFrame(rows,index=["ndcg","mrr","p5"]).T
