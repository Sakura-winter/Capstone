import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT,'code'))
import sys, re, numpy as np, pandas as pd
src=open(os.path.join(HERE,'analyze_aws.py')).read(); head=src[:src.index('rows, pj_all, att_all = [], {}, {}')]
sys.argv=['x',os.path.join(ROOT,'results/scores'),os.path.join(ROOT,'results/analysis')]; exec(head)
def metrics(d, sc):
    el=eligible(d); r=[]
    for j,g in d.groupby('job_id'):
        if j not in el: continue
        s=np.asarray(sc(g),float); a=g.relevance.to_numpy()
        # tie-aware: expected over random tie-breaking approximated by averaging 20 shuffles
        mrr=[];p5=[]
        for t in range(20):
            o=np.lexsort((np.random.default_rng(t).random(len(s)),-s)); rr=a[o]; pos=np.where(rr>0)[0]
            mrr.append(1/(pos[0]+1) if len(pos) else 0); p5.append(np.mean(rr[:5]>0))
        r.append((ndcg_score(a[None],s[None],k=5),np.mean(mrr),np.mean(p5)))
    return np.array(r).mean(0), len(r)
def top3(d,a,sc,pos):
    res=[]; at=a[a.position==pos]; J=JOBS[id(d)]
    for (j,r),x in at.groupby(['job_id','resume_id']):
        g=J[j].copy(); i=g.index[g.resume_id==r][0]
        for _,row in x.iterrows():
            if row.method in g.columns: g.loc[i,row.method]=row.score
        s=pd.Series(np.asarray(sc(g),float),index=g.index); res.append(((s.drop(i)>s[i]).sum()+1)<=3)
    return np.mean(res)
W=pd.read_csv(os.path.join(ROOT,'results/analysis/fusion_weights.csv'))
fams={'TF-IDF':[lambda s:single('TF-IDF')],'BM25':[lambda s:single('BM25')],'Coverage':[lambda s:single('Coverage')],
 'TF-IDF+Coverage':[lambda s:hyb('TF-IDF','Coverage',0.5)],'e5 zero-shot':[lambda s:single('e5-base-v2_zeroshot')]}
for v in ['standard','robust','robust_inside']:
    fams[f'FT-{v}']=[(lambda s,c=f'e5-base-v2_{v}_s{k}':single(c)) for k in (1,2,3)]
    fams[f'FT-{v}+Coverage']=[(lambda s,c=f'e5-base-v2_{v}_s{k}',w=W[W.model==f'{v} s{k}'].set_index('set').w_dense:hyb(c,'Coverage',w[s])) for k in (1,2,3)]
out=[]
for name,scs in fams.items():
    for setname,ss in [('main',SETS[:5]),('heldout',['heldout'])]:
        per=[]
        for sc_for in scs:
            M=np.zeros(3);n=0;t3={p:[] for p in POS}
            for s in ss:
                d,a=D[s]; m,k=metrics(d,sc_for(s)); M+=m*k; n+=k
                for p in POS: t3[p].append((top3(d,a,sc_for(s),p), a[a.position==p][['job_id','resume_id']].drop_duplicates().shape[0]))
            per.append(dict(ndcg=M[0]/n,mrr=M[1]/n,p5=M[2]/n,**{f'top3_{p}':sum(x*w for x,w in t3[p])/sum(w for _,w in t3[p]) for p in POS}))
        P=pd.DataFrame(per); row={'method':name,'set':setname}
        for c in P.columns: row[c]=P[c].mean(); row[c+'_sd']=P[c].std() if len(P)>1 else np.nan
        out.append(row); print(name,setname,{k:round(v,3) for k,v in row.items() if isinstance(v,float) and not k.endswith('_sd')},flush=True)
pd.DataFrame(out).to_csv(os.path.join(ROOT,'results/analysis/metrics_full.csv'),index=False)
