import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT,'code'))
import numpy as np, pandas as pd
from common import load, eligible, evaluate, skills
from sklearn.feature_extraction.text import TfidfVectorizer
out=[]
for which in ['main','heldout']:
    df=load(which)
    df['len']=df.resume_text_clean.str.split().str.len()
    df['nskills']=df.resume_text_clean.map(lambda t:len(skills(t)))
    v=TfidfVectorizer(sublinear_tf=True,stop_words='english',ngram_range=(1,2),max_features=50000).fit(df.drop_duplicates('job_id').job_description)
    R=v.transform(df.resume_text_clean); C=np.asarray(v.transform(df.drop_duplicates('job_id').job_description).mean(0)); C/=np.linalg.norm(C)
    df['centroid']=np.asarray(R@C.T).ravel()  # similarity to the average job: ignores which job
    df['random']=np.random.default_rng(0).random(len(df))
    for c in ['len','nskills','centroid','random']:
        m,_=evaluate(df,c); out.append(dict(set=which,method=c,**m)); print(which,c,{k:round(x,3) for k,x in m.items()})
pd.DataFrame(out).to_csv(os.path.join(ROOT,'results/analysis/resume_only.csv'),index=False)
