import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT,'code'))
import sys, re, numpy as np, pandas as pd
src=open(os.path.join(HERE,'analyze_aws.py')).read(); head=src[:src.index('rows, pj_all, att_all = [], {}, {}')]
sys.argv=['x',os.path.join(ROOT,'results/scores'),os.path.join(ROOT,'results/analysis')]; exec(head)
U={}
for s in SETS:
    u=pd.read_csv(os.path.join(ROOT,f"results/scores/attack_unseen_{s}.csv"),dtype={"job_id":str,"resume_id":str})
    u["method"]=u.method.map(lambda c: re.sub(r"_f\d$","",c)); U[s]=u
def rank(d,a,sc,pos,k):
    res={}; at=a[a.position==pos]; J=JOBS[id(d)]
    for (j,r),x in at.groupby(['job_id','resume_id']):
        g=J[j].copy(); i=g.index[g.resume_id==r][0]
        for _,row in x.iterrows():
            if row.method in g.columns: g.loc[i,row.method]=row.score
        s=pd.Series(np.asarray(sc(g),float),index=g.index); res[j]=((s.drop(i)>s[i]).sum()+1)<=k
    return pd.Series(res,dtype=float)
W=pd.read_csv(os.path.join(ROOT,'results/analysis/fusion_weights.csv'))
fams={'TF-IDF':[lambda s:single('TF-IDF')],'BM25':[lambda s:single('BM25')],'Coverage':[lambda s:single('Coverage')],
 'TF-IDF+Coverage':[lambda s:hyb('TF-IDF','Coverage',0.5)],'e5 zero-shot':[lambda s:single('e5-base-v2_zeroshot')]}
for v in ['standard','robust','robust_inside']:
    fams[f'FT-{v}']=[(lambda s,c=f'e5-base-v2_{v}_s{k}':single(c)) for k in (1,2,3)]
    fams[f'FT-{v}+Coverage']=[(lambda s,c=f'e5-base-v2_{v}_s{k}',w=W[W.model==f'{v} s{k}'].set_index('set').w_dense:hyb(c,'Coverage',w[s])) for k in (1,2,3)]
ATT=[('trained recipe (prepend)',None,'prepend'),('once10','U','once10'),('top20','U','top20'),('skills','U','skills'),('sentence','U','sentence')]
rows=[]; PJ={}
for name,scs in fams.items():
    for setname,ss in [('main',SETS[:5]),('heldout',['heldout'])]:
        for an,src_,pos in ATT:
            for k in (1,3):
                per=[]
                for sc_for in scs:
                    per.append(pd.concat([rank(D[s][0], U[s] if src_ else D[s][1], sc_for(s), pos, k) for s in ss]))
                P=pd.concat(per,axis=1); PJ[(name,setname,an,k)]=P.mean(1)
                rows.append(dict(method=name,set=setname,attack=an,k=k,rate=100*P.mean().mean(),sd=100*P.mean().std() if P.shape[1]>1 else np.nan,n=len(P)))
        print(name,flush=True)
T=pd.DataFrame(rows); T.to_csv(os.path.join(ROOT,'results/analysis/unseen_attacks.csv'),index=False)
pd.to_pickle(PJ,os.path.join(ROOT,'results/analysis/unseen_perjob.pkl'))
for setname in ['main','heldout']:
  for k in (1,3):
    print(f'\n== {setname} rank<={k} (%) ==')
    print(T[(T.set==setname)&(T.k==k)].pivot(index='method',columns='attack',values='rate').reindex(list(fams)).round(1)[[a for a,_,_ in ATT]].to_string())
