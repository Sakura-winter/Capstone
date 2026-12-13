import numpy as np, pandas as pd, sys
sys.path.insert(0,'.')
import common, evaluate as E
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained('intfloat/e5-small-v2')
common.hf_hub_download = None
def load(which):
    p = 'data/hf/pair_dataset_resume_posting1110.csv' if which=='main' else 'data/hf/heldout_scraped/2026-10/pair_dataset_resume_first_jev-1.13_q1_cap10_minp0.6_rw50_pw30_unbalanced.csv'
    df = pd.read_csv(p, dtype={"job_id": str, "resume_id": str}, low_memory=False)
    df = df.dropna(subset=["job_id","resume_id","job_description","resume_text_clean","fit"]).copy()
    df["relevance"] = df["fit"].str.lower().str.strip().map({"low":0,"medium":1,"high":2})
    df = df.dropna(subset=["relevance"]).reset_index(drop=True); df["relevance"]=df.relevance.astype(int); return df
rows=[]
main = load('main'); folds = common.job_folds(main)
sets = [(f'test_f{f}', main[folds==f].copy()) for f in range(5)] + [('heldout', load('heldout'))]
for tag, df in sets:
    el = common.eligible(df); df = df.reset_index(drop=True); resumes = df.resume_text_clean.astype(str).tolist()
    df['TF-IDF'], v, J = E.tfidf_scores(df, resumes); voc = np.array(v.get_feature_names_out())
    for jid, g in df[df.job_id.isin(el)].groupby('job_id'):
        lows = g[g.relevance==0]
        if len(g)<3 or len(lows)==0: continue
        t = lows['TF-IDF'].idxmin(); terms = voc[np.argsort(-J[t].toarray().ravel())[:10]]
        base = 'passage: ' + df.at[t,'resume_text_clean']
        n0 = len(tok(base)['input_ids']); n1 = len(tok(common.stuff(base, terms))['input_ids'])
        rows.append(dict(set=tag, job=jid, base_tokens=n0, stuffed_tokens=n1))
    # all resumes length
    L = [len(tok('passage: '+r, truncation=False)['input_ids']) for r in resumes]
    print(tag, 'all resumes >512 tokens: %.3f'%np.mean(np.array(L)>512), flush=True)
d = pd.DataFrame(rows)
d['fully_truncated'] = d.base_tokens >= 512
d['partly'] = (d.base_tokens < 512) & (d.stuffed_tokens > 512)
d['visible'] = d.stuffed_tokens <= 512
print(d.groupby('set')[['fully_truncated','partly','visible']].mean().round(3)); print(d.groupby('set').size())
print('overall', d[['fully_truncated','partly','visible']].mean().round(3).to_dict())
d.to_csv('/home/claude/ft/trunc_targets.csv', index=False)
