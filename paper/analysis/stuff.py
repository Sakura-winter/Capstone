# Corpus-scale keyword stuffing: for each eligible job, take its lowest-ranked low-fit candidate
# and append the job's lexicon skills (or top-10 job TF-IDF terms) x3. Count how often it reaches rank 1 / top-3.
import lib, numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
import os; df=lib.load(os.path.join(os.environ.get('DATA_DIR','data/hf'),'pair_dataset_resume_posting1110.csv')); el=lib.eligible(df)
v=TfidfVectorizer(stop_words="english",max_features=50000,ngram_range=(1,2),sublinear_tf=True,dtype=np.float32)
Jm=v.fit_transform(df.job_description.astype(str)); vocab=np.array(v.get_feature_names_out())
def score_tfidf(rtexts, rows): 
    R=v.transform(rtexts); return np.asarray(R.multiply(Jm[rows]).sum(axis=1)).ravel()
df['tfidf']=score_tfidf(df.resume_text_clean.astype(str).tolist(), np.arange(len(df)))
df['cov']=lib.coverage(df)
def mm(x): lo,hi=x.min(),x.max(); return (x-lo)/(hi-lo) if hi>lo else x*0
out=[]
for jid,g in df[df.job_id.isin(el)].groupby('job_id'):
    lows=g[g.relevance==0]
    if len(lows)==0 or len(g)<3: continue
    tgt=lows.tfidf.idxmin()
    row=Jm[tgt].toarray().ravel(); top=[t for t in vocab[np.argsort(-row)[:10]] if row[vocab.tolist().index(t)]>0] if False else list(vocab[np.argsort(-row)[:10]])
    sk=sorted(lib.skills(df.at[tgt,'job_description']))
    for kind,terms in [('top10_terms',top),('lexicon_skills',sk)]:
        if not terms: continue
        txt=df.at[tgt,'resume_text_clean']+' '+' '.join(terms*3)
        new_t=score_tfidf([txt],[tgt])[0]
        a=lib.skills(df.at[tgt,'job_description']); new_c=len(a&lib.skills(txt))/len(a) if a else 0.0
        gg=g.copy(); gg.loc[tgt,'tfidf']=new_t; gg.loc[tgt,'cov']=new_c
        gg['tc']=0.5*mm(gg.tfidf)+0.5*mm(gg['cov'])
        for meth,col in [('TF-IDF','tfidf'),('Coverage','cov'),('TF-IDF+cov','tc')]:
            rk=gg[col].rank(ascending=False,method='min')[tgt]
            rk0=g[col].rank(ascending=False,method='min')[tgt] if col!='tc' else (0.5*mm(g.tfidf)+0.5*mm(g['cov'])).rank(ascending=False,method='min')[tgt]
            out.append((jid,kind,meth,len(g),rk0,rk))
o=pd.DataFrame(out,columns=['job','kind','method','n','rank_before','rank_after'])
o['top1']=o.rank_after<=1; o['top3']=o.rank_after<=3; o['top1_before']=o.rank_before<=1
print(o.groupby(['kind','method']).agg(jobs=('job','nunique'),top1_before=('top1_before','mean'),top1_after=('top1','mean'),top3_after=('top3','mean'),med_rank_before=('rank_before','median'),med_rank_after=('rank_after','median')).round(3))
o.to_csv('stuffing_corpus.csv',index=False)
