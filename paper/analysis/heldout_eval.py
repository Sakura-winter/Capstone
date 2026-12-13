import lib, numpy as np, pandas as pd, itertools
from scipy import stats
from sklearn.feature_extraction.text import CountVectorizer
import scipy.sparse as sp
h=pd.read_pickle('heldout_scores.pkl'); el=lib.eligible(h)
cv=CountVectorizer(stop_words='english',token_pattern=r"(?u)\b\w[\w+#.]*\b")
R=cv.fit_transform(h.resume_text_clean.astype(str)).tocsr(); Q=(cv.transform(h.job_description.astype(str))>0).astype(np.float32)
N=R.shape[0]; dfr=np.asarray((R>0).sum(0)).ravel(); idf=np.log(1+(N-dfr+0.5)/(dfr+0.5)); dl=np.asarray(R.sum(1)).ravel(); avg=dl.mean()
Rc=R.tocoo(); W=sp.csr_matrix((idf[Rc.col]*Rc.data*2.2/(Rc.data+1.2*(0.25+0.75*dl[Rc.row]/avg)),(Rc.row,Rc.col)),shape=R.shape)
h['bm25']=np.asarray(W.multiply(Q).sum(1)).ravel()
def mm(c):
    g=h.groupby('job_id')[c]; lo=g.transform('min'); hi=g.transform('max'); return ((h[c]-lo)/(hi-lo).replace(0,np.nan)).fillna(0)
h['tfidf_cov']=0.5*mm('tfidf_score')+0.5*mm('cov')
M={'TF-IDF':'tfidf_score','BM25':'bm25','MiniLM':'minilm_score','EmbeddingGemma 2':'gemma_score','Skill coverage only':'cov','Hybrid (Gemma + coverage, raw)':'hybrid_score','TF-IDF + coverage (norm.)':'tfidf_cov'}
res={m:lib.per_job(h,c,el) for m,c in M.items()}
rng=np.random.default_rng(0); rnd=[]
for _ in range(200): h['_r']=rng.random(len(h)); rnd.append(lib.per_job(h,'_r',el))
res['Random']=sum(rnd)/len(rnd)
tab=pd.DataFrame({m:r.mean() for m,r in res.items()}).T
print(tab.round(3)); print('eligible',len(el), 'cands', h[h.job_id.isin(el)].groupby('job_id').size().describe().to_dict())
rows=[]
for m in M:
    if m=='TF-IDF':continue
    d=res[m].ndcg-res['TF-IDF'].ndcg
    bs=[d.to_numpy()[rng.integers(0,len(d),len(d))].mean() for _ in range(5000)]
    p=stats.wilcoxon(res[m].ndcg,res['TF-IDF'].ndcg).pvalue if (d!=0).any() else 1
    rows.append((m,d.mean(),*np.percentile(bs,[2.5,97.5]),p))
s=pd.DataFrame(rows,columns=['m','d','lo','hi','p']).sort_values('p'); k=len(s); s['ph']=np.minimum(1,np.maximum.accumulate((k-np.arange(k))*s.p.values)); print(s.round(4))
d=res['EmbeddingGemma 2'].ndcg-res['MiniLM'].ndcg; print('gemma-minilm',d.mean(), stats.wilcoxon(res['EmbeddingGemma 2'].ndcg,res['MiniLM'].ndcg).pvalue)
# score separation
for c in ['tfidf_score','gemma_score','minilm_score']:
    g=h.groupby('relevance')[c].agg(['mean','std']); print(c, g.round(4).to_dict())
tab.to_csv('heldout_table.csv'); s.to_csv('heldout_sig.csv',index=False)
