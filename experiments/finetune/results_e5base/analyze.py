import pandas as pd, numpy as np, json
U='/mnt/user-data/uploads/'
src={0:'results_fold0',1:'results_fold1',2:'results_fold2',3:'results_fold3',4:'results_fold4'}
def clean(c): return c.replace('runs/','').replace('/model','')
frames=[]
for f,d in src.items():
    p=pd.read_csv(f'{U}{d}/results/perjob_test_f{f}.csv',index_col=0); p.columns=[clean(c) for c in p.columns]
    p=p.rename(columns={f'e5-base-v2_standard_s1_f{f}':'FT-standard',f'e5-base-v2_robust_s1_f{f}':'FT-robust','intfloat/e5-base-v2':'e5-base zero-shot'})
    p['fold']=f; frames.append(p)
P=pd.concat(frames); P.index.name='job'
print(P.shape, P.index.nunique())
M=['TF-IDF','BM25','Coverage','TF-IDF+Coverage','e5-base zero-shot','FT-standard','FT-robust']
rng=np.random.default_rng(0)
def paired(a,b,n=20000):
    d=(a-b).to_numpy(); obs=d.mean()
    s=rng.choice([-1,1],size=(n,len(d)))
    p=(np.abs((s*d).mean(1))>=abs(obs)-1e-12).mean()
    bs=np.array([d[rng.integers(0,len(d),len(d))].mean() for _ in range(5000)])
    return obs,np.percentile(bs,2.5),np.percentile(bs,97.5),p
tab=P.groupby('fold')[M].mean().T; tab['pooled']=P[M].mean(); tab['fold_sd']=P.groupby('fold')[M].mean().std().values
print(tab.round(4))
cmp=[('FT-standard','TF-IDF'),('FT-standard','BM25'),('FT-standard','TF-IDF+Coverage'),('FT-standard','e5-base zero-shot'),('FT-robust','FT-standard'),('FT-robust','TF-IDF'),('FT-robust','TF-IDF+Coverage')]
rows=[]
for a,b in cmp:
    o,l,h,p=paired(P[a],P[b]); wins=(P[a]>P[b]).sum(); loss=(P[a]<P[b]).sum()
    rows.append(dict(comparison=f'{a} - {b}',diff=o,ci_lo=l,ci_hi=h,p=p,wins=wins,losses=loss,folds_a_better=int((P.groupby('fold')[a].mean()>P.groupby('fold')[b].mean()).sum())))
R=pd.DataFrame(rows)
# Holm
o=np.argsort(R.p.values); m=len(R); adj=np.zeros(m); run=0
for i,k in enumerate(o): run=max(run,min(1,(m-i)*R.p.values[k])); adj[k]=run
R['p_holm']=adj; print(R.round(4).to_string(index=False))
# heldout
H=pd.read_csv(U+'results_fold0/results/perjob_heldout.csv',index_col=0); H.columns=[clean(c) for c in H.columns]
H=H.rename(columns={'e5-base-v2_standard_s1_f0':'FT-standard','e5-base-v2_robust_s1_f0':'FT-robust','intfloat/e5-base-v2':'e5-base zero-shot'})
print('heldout means',H[M].mean().round(4).to_dict())
hr=[]
for a,b in [('FT-standard','TF-IDF'),('FT-standard','TF-IDF+Coverage'),('FT-robust','TF-IDF'),('FT-robust','TF-IDF+Coverage'),('FT-robust','FT-standard'),('FT-standard','e5-base zero-shot')]:
    o,l,h,p=paired(H[a],H[b]); hr.append(dict(comparison=f'{a} - {b}',diff=o,ci_lo=l,ci_hi=h,p=p))
HR=pd.DataFrame(hr); print(HR.round(4).to_string(index=False))
# attack pooled (weighted by jobs)
A=[]
for f,d in src.items():
    a=pd.read_csv(f'{U}{d}/results/attack_test_f{f}.csv'); a['method']=a.method.map(clean).replace({f'e5-base-v2_standard_s1_f{f}':'FT-standard',f'e5-base-v2_robust_s1_f{f}':'FT-robust','intfloat/e5-base-v2':'e5-base zero-shot'}); a['fold']=f; A.append(a)
A=pd.concat(A)
w=lambda g: pd.Series({k:np.average(g[k],weights=g.jobs) for k in ['rank1_before','rank1_after','top3_after']}|{'jobs':g.jobs.sum()})
AT=A.groupby('method').apply(w).loc[M]; print(AT.round(3))
P.to_csv('perjob_test_pooled.csv'); tab.to_csv('ndcg_by_fold.csv'); R.to_csv('tests_test.csv',index=False); HR.to_csv('tests_heldout.csv',index=False); AT.to_csv('attack_pooled.csv')
