import lib, numpy as np, pandas as pd, itertools, json
from scipy import stats
from sklearn.feature_extraction.text import CountVectorizer
import os; df=lib.load(os.path.join(os.environ.get('DATA_DIR','data/hf'),'pair_dataset_resume_posting1110.csv'))
s=pd.read_csv('/mnt/user-data/uploads/capstone/paper/analysis/scores_compact.csv',dtype={'job_id':str,'resume_id':str})
df=df.merge(s[['pair_id','tfidf_score','minilm_score','gemma_score','skill_coverage_extracted','hybrid_score']],on='pair_id',how='left')
assert df.gemma_score.notna().all()
el=lib.eligible(df)
df['cov']=lib.coverage(df)
print('cov matches original:',np.allclose(df['cov'],df.skill_coverage_extracted))
# BM25: resumes as documents, job description as query
cv=CountVectorizer(stop_words='english',token_pattern=r"(?u)\b\w[\w+#.]*\b")
R=cv.fit_transform(df.resume_text_clean.astype(str)).tocsr()
Q=(cv.transform(df.job_description.astype(str))>0).astype(np.float32).tocsr()
N=R.shape[0]; dfreq=np.asarray((R>0).sum(0)).ravel()
idf=np.log(1+(N-dfreq+0.5)/(dfreq+0.5))
dl=np.asarray(R.sum(1)).ravel(); avg=dl.mean(); k1,b=1.2,0.75
Rc=R.tocoo(); denom=Rc.data+k1*(1-b+b*dl[Rc.row]/avg)
import scipy.sparse as sp
W=sp.csr_matrix((idf[Rc.col]*Rc.data*(k1+1)/denom,(Rc.row,Rc.col)),shape=R.shape)
df['bm25']=np.asarray(W.multiply(Q).sum(1)).ravel()
# within-job normalisation helpers
def mm(col):
    g=df.groupby('job_id')[col]; lo=g.transform('min'); hi=g.transform('max')
    return ((df[col]-lo)/(hi-lo).replace(0,np.nan)).fillna(0)
for c in ['tfidf_score','gemma_score','minilm_score','cov','bm25']: df[c+'_mm']=mm(c)
def rrf(*cols,k=60):
    out=0
    for c in cols: out=out+1/(k+df.groupby('job_id')[c].rank(ascending=False,method='average'))
    return out
df['rrf_tfidf_gemma']=rrf('tfidf_score','gemma_score')
df['rrf_tfidf_gemma_cov']=rrf('tfidf_score','gemma_score','cov')
df['hyb_mm_gemma']=0.5*df.gemma_score_mm+0.5*df.cov_mm
df['tfidf_cov']=0.5*df.tfidf_score_mm+0.5*df.cov_mm
df['dataset_cosine']=df['cosine']
methods={'TF-IDF':'tfidf_score','BM25':'bm25','MiniLM':'minilm_score','EmbeddingGemma 2':'gemma_score',
 'Skill coverage only':'cov','Hybrid (paper, raw)':'hybrid_score','Hybrid (min-max norm.)':'hyb_mm_gemma',
 'TF-IDF + coverage (norm.)':'tfidf_cov','RRF(TF-IDF, Gemma)':'rrf_tfidf_gemma','RRF(TF-IDF, Gemma, coverage)':'rrf_tfidf_gemma_cov',
 'Dataset selection cosine':'dataset_cosine'}
res={m:lib.per_job(df,c,el) for m,c in methods.items()}
# random baseline: expected over 200 permutations
rng=np.random.default_rng(0); rnd=[]
for i in range(200):
    df['_r']=rng.random(len(df)); rnd.append(lib.per_job(df,'_r',el))
res['Random']=sum(rnd)/len(rnd)
tab=pd.DataFrame({m:r.mean() for m,r in res.items()}).T.round(4)
print(tab.sort_values('ndcg',ascending=False))
# significance vs TF-IDF (Wilcoxon, Holm over comparisons listed)
base=res['TF-IDF'].ndcg
rows=[]
for m in methods:
    if m=='TF-IDF': continue
    x=res[m].ndcg; d=x-base
    p=stats.wilcoxon(x,base).pvalue if (d!=0).any() else 1.0
    bs=[d.to_numpy()[rng.integers(0,len(d),len(d))].mean() for _ in range(5000)]
    rows.append((m,d.mean(),*np.percentile(bs,[2.5,97.5]),(d>1e-9).sum(),(d.abs()<=1e-9).sum(),(d<-1e-9).sum(),p))
sig=pd.DataFrame(rows,columns=['method','delta','lo','hi','win','tie','loss','p']).sort_values('p')
m_=len(sig); sig['p_holm']=np.minimum(1,np.maximum.accumulate((m_-np.arange(m_))*sig.p.values))
print(sig.round(4).to_string())
# alpha sweep for gemma+cov (raw, as in paper) and normalised, and tfidf+cov
sw=[]
for a in np.round(np.arange(0,1.01,0.1),1):
    df['_h']=a*df.gemma_score+(1-a)*df['cov']; r1=lib.per_job(df,'_h',el).ndcg.mean()
    df['_h']=a*df.gemma_score_mm+(1-a)*df.cov_mm; r2=lib.per_job(df,'_h',el).ndcg.mean()
    df['_h']=a*df.tfidf_score_mm+(1-a)*df.cov_mm; r3=lib.per_job(df,'_h',el).ndcg.mean()
    sw.append((a,r1,r2,r3))
sw=pd.DataFrame(sw,columns=['alpha','gemma_cov_raw','gemma_cov_mm','tfidf_cov_mm']);print(sw.round(4))
# why hybrid==gemma: S_J empty?
df['sj_empty']=[len(lib.skills(t))==0 for t in df.job_description]
pj=df[df.job_id.isin(el)].groupby('job_id').agg(sj=('sj_empty','first'),covvar=('cov','nunique'))
print('eligible jobs with empty S_J:',pj.sj.mean(), pj.sj.sum(), ' constant coverage (incl empty):',(pj.covvar==1).mean())
tab.to_csv('extra_main_table.csv'); sig.to_csv('extra_main_sig.csv',index=False); sw.to_csv('alpha_sweep.csv',index=False)
df[['pair_id','job_id','relevance','bm25','cov','tfidf_score','gemma_score']].to_pickle('main_extra.pkl')
