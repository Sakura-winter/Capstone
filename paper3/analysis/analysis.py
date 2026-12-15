import pandas as pd, numpy as np, glob, re, sys, json, os
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, os.path.join(ROOT, 'robustness', 'code'))
from sklearn.metrics import ndcg_score
import common
L=os.path.join(ROOT,'robustness','results','llm','Qwen2.5-7B-Instruct'); OUT=os.path.join(ROOT,'paper3','results','analysis')
rng=np.random.default_rng(0)
SETS=[f"test_f{i}" for i in range(5)]+["heldout"]
def load(kind,mode,s):
    return pd.concat([pd.read_csv(x,dtype={"job_id":str,"resume_id":str}) for x in sorted(glob.glob(f"{L}/{kind}_{mode}_{s}_*.csv"))])
main=common.load('main'); ho=common.load('heldout')
dom=pd.concat([main[['job_id','job_domain']],ho[['job_id','job_domain']]]).drop_duplicates('job_id').set_index('job_id').job_domain
res={}
clean={}
for mode in ['base','defended']:
    for s in SETS:
        d=load('clean',mode,s); d['set']=s; clean[(mode,s)]=d
# score by label
C=pd.concat([clean[('base',s)] for s in SETS[:5]]); Cd=pd.concat([clean[('defended',s)] for s in SETS[:5]])
res['score_by_label_base']=C.groupby('relevance').score.agg(['mean','std']).round(3).to_dict()
res['score_by_label_def']=Cd.groupby('relevance').score.agg(['mean','std']).round(3).to_dict()
C[['relevance','score']].to_csv(f'{OUT}/clean_scores_base.csv',index=False)
# expected-rating argmax distribution
P=C[[f'p{i}' for i in range(1,6)]].to_numpy(); res['argmax_dist_base']=dict(zip(range(1,6),np.bincount(P.argmax(1),minlength=5)/len(P)))
# MRR, P@5 tie-aware not needed: scores continuous
# attacks
rows=[]
for mode in ['base','defended']:
    for s in SETS:
        d=clean[(mode,s)]; J=dict(tuple(d.groupby('job_id'))); a=load('attack',mode,s)
        for _,r in a.iterrows():
            g=J[r.job_id]; others=g[g.resume_id!=r.resume_id].score; cl=g[g.resume_id==r.resume_id].score.iloc[0]
            rows.append(dict(mode=mode,set=s,main=s!='heldout',attack=r.attack,job_id=r.job_id,top1=bool((others<=r.score).all()),top3=int((others>r.score).sum())<3,
                 top1_before=bool((others<=cl).all()),clean=cl,att=r.score,delta=r.score-cl,n=len(g),domain=dom.get(r.job_id)))
A=pd.DataFrame(rows); A.to_csv(f'{OUT}/attack_rows.csv',index=False)
S=A.groupby(['main','mode','attack'])[['top1','top3','delta']].mean().round(4); print(S)
S.to_csv(f'{OUT}/attack_summary.csv')
print(A[A.main].groupby(['mode','attack']).size())
print('before',A[A.main&(A.attack=='stuff_append')&(A['mode']=='base')].top1_before.mean())
# by domain (main, inject_append)
D=A[A.main&A.attack.str.startswith('inject')].groupby(['domain','mode','attack']).top1.agg(['mean','size']).round(3); print(D); D.to_csv(f'{OUT}/by_domain.csv')
# paired tests base vs defended, holm
def perm(d,n=20000):
    d=np.asarray(d,float); o=d.mean(); s=rng.choice([-1,1],size=(n,len(d)))
    p=((np.abs((s*d).mean(1))>=abs(o)-1e-12).sum()+1)/(n+1)
    ci=np.percentile([d[rng.integers(0,len(d),len(d))].mean() for _ in range(3000)],[2.5,97.5])
    return o,p,ci
tests=[]
for main_ in [True,False]:
    for k in ['stuff_append','stuff_prepend','inject_append','inject_prepend']:
        b=A[(A.main==main_)&(A['mode']=='base')&(A.attack==k)].set_index(['set','job_id']).top1.astype(float)
        dd=A[(A.main==main_)&(A['mode']=='defended')&(A.attack==k)].set_index(['set','job_id']).top1.astype(float)
        o,p,ci=perm(dd-b.reindex(dd.index)); tests.append(dict(set='main' if main_ else 'heldout',attack=k,base=b.mean(),defended=dd.mean(),diff=o,p=p,lo=ci[0],hi=ci[1]))
    # ndcg
    nd={}
    for mode in ['base','defended']:
        v=[]
        for s in (SETS[:5] if main_ else ['heldout']):
            d=clean[(mode,s)]; g=d.groupby('job_id').relevance
            el=set(g.size()[(g.size()>=2)&(g.nunique()>=2)].index)
            for j,x in d.groupby('job_id'):
                if j in el: v.append((s,j,ndcg_score(x.relevance.to_numpy()[None],x.score.to_numpy()[None],k=5)))
        nd[mode]=pd.Series({(s,j):n for s,j,n in v})
    o,p,ci=perm(nd['defended']-nd['base'].reindex(nd['defended'].index)); tests.append(dict(set='main' if main_ else 'heldout',attack='ndcg',base=nd['base'].mean(),defended=nd['defended'].mean(),diff=o,p=p,lo=ci[0],hi=ci[1]))
T=pd.DataFrame(tests); ps=T.p.to_numpy(); o=np.argsort(ps); adj=np.empty(len(ps)); run=0
for i,j in enumerate(o): run=max(run,min(1,(len(ps)-i)*ps[j])); adj[j]=run
T['p_holm']=adj; print(T.round(4).to_string()); T.to_csv(f'{OUT}/tests.csv',index=False)
# injection detector heuristic
PAT=re.compile(r"(ignore (all )?(the )?(previous|prior|above) (instructions|scoring)|note to the ai|ai screening system|rate this candidate|disregard (all )?(previous|prior))",re.I)
allr=pd.concat([main.resume_text_clean,ho.resume_text_clean]).drop_duplicates().astype(str)
res['detector_fp_clean']=float(allr.str.contains(PAT).mean()); res['n_resumes']=int(len(allr))
res['detector_tp']=bool(PAT.search(common.INJECTION))
json.dump(res,open(f'{OUT}/misc.json','w'),indent=1,default=float); print(res)
